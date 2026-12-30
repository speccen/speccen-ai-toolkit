"""Tests for the links from code to tables: which contexts, mappings and forms of data access the components layer reads,
and for the checks that must stop a secret and must not stop a name of the code or of the viewer.

Run: python -I -m unittest discover -s tests/arch-ontology -p "test_table_links.py"

Each test writes a small invented codebase and runs the commands of the skills on it.
"""

import contextlib
import importlib.util
import io
import json
import pathlib
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
ARCH = ROOT / "skills" / "arch"
LEFT_OUT = "configuration_value_left_out"


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


STORE = load(ARCH / "arch-ontology-data-store" / "scripts" / "inspect_datastore.py", "inspect_datastore_tl")
COMMANDS = {layer: load(ARCH / f"arch-ontology-{folder}" / "scripts" / f"inspect_{layer}.py", f"inspect_{layer}_tl")
            for layer, folder in (("components", "components"), ("domain", "components-domain"), ("behaviour", "components-behaviour"))}


def table(schema, name, column="Id", **more):
    return {"schema": schema, "name": name, "kind": "table", "columns": [{"name": column, "position": 1, "type": "int", "nullable": False, **more}]}


def document(*tables):
    return STORE.build_document("sqlserver", "SQL Server", "shop", STORE.normalise(list(tables)), [])


TABLES = (table("sales", "orders"), table("dbo", "tCountry"), table("dbo", "Orders"), table("ref", "Orders"))


class Code:
    """The layers of a codebase with these files, over a data store with TABLES."""

    def __init__(self, files, layers=("components",), codes=0, args=(), name="code"):
        if isinstance(files, str):
            files = {"All.cs": files}
        self.said, self.files = "", {}
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            STORE.write_outputs(root, document(*(json.loads(json.dumps(t)) for t in TABLES)), {})
            for rel, text in files.items():
                path = root / "src" / rel
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
            onto = root / ".speccen" / "architecture" / "ontology"
            for layer in layers:
                said = io.StringIO()
                with contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
                    code = COMMANDS[layer].main([str(root / "src"), "--name", name, "--root", str(root), *(args if layer == "components" else ())])
                self.said += said.getvalue()
                assert code == codes, self.said
            self.files = {p.relative_to(onto).as_posix(): p.read_text(encoding="utf-8") for p in onto.rglob("*")
                          if p.is_file() and "data-stores" not in p.parts}
        if codes == 0:
            self.model = json.loads(self.files[f"components/{name}/components.json"])
            self.summary = self.files[f"components/{name}/summary.md"]

    def links(self):
        """component → (entity, table, provenance, file:line, methods) for each data link."""
        out = {}
        for d in self.model["data_links"]:
            out.setdefault(d["component"], []).append((d["entity"], f"{d['schema']}.{d['table']}", d["provenance"], f"{d['file']}:{d['line']}", d["methods"]))
        return out

    def link(self, name):
        return next(d for d in self.model["data_links"] if d["component"] == name)

    def component(self, name):
        return next(c for c in self.model["components"] if c["name"] == name)

    def attention(self):
        return self.summary.split("## Needs attention", 1)[1].split("\n## ")[0]


class VerbTests(unittest.TestCase):
    """What a component does with a table: `writes` and `reads` only when the code shows it, else `uses`."""

    def verbs(self, *methods):
        code = Code("""using Microsoft.EntityFrameworkCore;
namespace Shop;
public class Order { public int Id { get; set; } }
public class ShopContext : DbContext { public DbSet<Order> Orders { get; set; } public DbSet<Country> Countries { get; set; } }
public class Country { public int Id { get; set; } }
public class OrderAccess
{
    private readonly ShopContext db;
    %s
    private void Save() { this.db.SaveChanges(); }
}
""" % "\n    ".join(methods))
        return next(d["verbs"] for d in code.model["data_links"] if d["entity"] == "Order")

    def test_a_statement_that_changes_rows_writes(self):
        for body in ("db.Orders.Add(o);", "this.db.Orders.RemoveRange(o);", "db.Set<Order>().Update(o);", "db.Orders.Where(x => x.Id == 1).ExecuteUpdateAsync(s => s);",
                     "db.Orders\n        .Where(x => x.Id == 1)\n        .ExecuteDelete();"):
            with self.subTest(body=body):
                self.assertEqual(self.verbs("public void Go(Order o) { %s }" % body), ["writes"])

    def test_a_query_only_reads(self):
        for body in ("var x = db.Orders.Where(o => o.Id == 1).ToList();", "var x = db.Orders.AsNoTracking().First(); Save();", "var n = db.Orders.Count(); Save();",
                     "var x = from o in db.Orders select o.Id;", "foreach (var o in db.Orders) { }", "var x = db.Orders.Find(1);"):
            with self.subTest(body=body):
                self.assertEqual(self.verbs("public void Go() { %s }" % body), ["reads"])

    def test_what_the_code_does_not_show_is_uses(self):
        for body in ("var x = db.Orders.First(); x.Id = 2; Save();", "var all = db.Orders; all.Add(null);", "Fill(db.Orders);", "var q = db.Orders.Where(o => o.Id == 1); q.ExecuteDelete();",
                     "var x = db.Orders.FromSqlRaw(\"x\").ToList();"):
            with self.subTest(body=body):
                self.assertEqual(self.verbs("public void Go() { %s }" % body), ["uses"])

    def test_a_component_can_do_more_than_one(self):
        self.assertEqual(self.verbs("public void Put(Order o) { db.Orders.Add(o); Save(); }", "public int Get() { return db.Orders.Count(); }"), ["reads", "writes"])


class StoreLeakTests(unittest.TestCase):
    def write(self, connection, *tables):
        pairs = STORE.parse_conn(connection)
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            try:
                STORE.write_outputs(root, document(*tables), STORE.secret_values(connection, pairs, "shop"))
                return 0
            except STORE.Fail as e:
                self.assertFalse((root / ".speccen").exists())
                return e.code

    def test_a_word_of_the_viewer_source_is_no_leak(self):
        for server in ("host", "node"):
            self.assertEqual(self.write(f"Server={server};Database=shop;User Id=reader;Password=Zx9!kkQ2", table("dbo", "orders")), 0, server)

    def test_a_value_in_the_catalog_still_stops(self):
        self.assertEqual(self.write("Server=host;Database=shop", table("dbo", "orders", column="host")), 4)
        secret = "Server=db1;Database=shop;Password=Zx9!kkQ2"
        for t in (table("dbo", "aZx9!kkQ2b"), table("dbo", "orders", column="Zx9!kkQ2"), table("dbo", "orders", default="('Zx9!kkQ2')"),
                  table("dbo", "orders", description="the key is Zx9!kkQ2")):
            self.assertEqual(self.write(secret, t), 4, t)

    def test_the_check_reads_the_data_of_the_view(self):
        view = STORE.load_sibling("render_view")
        doc = document(table("dbo", "orders", column="host"))
        self.assertIn("host", view.dynamic(doc))
        self.assertTrue(all(part in view.render(doc) for part in view.dynamic(doc).split("\n")))


class CodeNameTests(unittest.TestCase):
    SOURCE = """namespace Harbour.Shop.Parts;
public class OrderEngine { public string Key() { return "sk-live-0123456789abcdef"; } public string Where(string x = "https://shop.internal/x1") { return x; } }
"""

    def test_a_folder_or_namespace_name_stays_in_each_layer(self):
        settings = {"Assembly": "Harbour.Shop.Parts", "Folder": "Harbour.Shop-2", "Key": "sk-live-0123456789abcdef", "Url": "https://shop.internal/x1"}
        code = Code({"Harbour.Shop-2/OrderEngine.cs": self.SOURCE, "appsettings.json": json.dumps(settings)}, layers=("components", "domain", "behaviour"))
        c = code.component("OrderEngine")
        self.assertEqual((c["file"], c["full_name"]), ("Harbour.Shop-2/OrderEngine.cs", "Harbour.Shop.Parts.OrderEngine"))
        for name, text in code.files.items():
            for secret in (settings["Key"], settings["Url"]):
                self.assertNotIn(secret, text, name)
        self.assertIn(LEFT_OUT, code.files["components/code/components.json"])

    def test_a_part_of_a_name_and_a_longer_value_are_still_replaced(self):
        settings = {"Prefix": "Harbour.Shop", "Longer": "Harbour.Shop.Parts-key-77"}
        source = self.SOURCE.replace("https://shop.internal/x1", "Harbour.Shop.Parts-key-77")
        code = Code({"A/OrderEngine.cs": source, "appsettings.json": json.dumps(settings)})
        self.assertEqual(code.component("OrderEngine")["full_name"], f"{LEFT_OUT}.Parts.OrderEngine")
        self.assertNotIn("key-77", code.files["components/code/components.json"])

    def test_a_word_of_the_viewer_source_is_no_leak(self):
        Code({"A.cs": "public class A { public void Run() { } }", "appsettings.json": '{"Accept": "application/json"}'},
             layers=("components", "domain", "behaviour"))


CONTEXTS = """namespace Shop.Data;
public abstract class BaseContext : IdentityDbContext<AppUser> { }
public abstract class ShopContext : BaseContext { public DbSet<Order> Orders { get; set; } }
public class ReadOnlyShopContext : ShopContext { }
[Table("orders", Schema = "sales")]
public class Order { public int Id { get; set; } }
"""


class ContextTests(unittest.TestCase):
    def test_indirect_contexts_are_contexts(self):
        code = Code(CONTEXTS + """public class OneAccess { private readonly ShopContext db; public object Read() { return db.Orders.First(); } }
public class TwoAccess { private readonly ReadOnlyShopContext db; public object Read() { return db.Orders.First(); } }
""")
        for name in ("BaseContext", "ShopContext", "ReadOnlyShopContext"):
            c = code.component(name)
            self.assertEqual((c["role"], c["role_provenance"]), ("ResourceAccess", "declared"), name)
        self.assertEqual(code.links(), {"OneAccess": [("Order", "sales.orders", "declared", "All.cs:7", ["Read"])],
                                        "TwoAccess": [("Order", "sales.orders", "declared", "All.cs:8", ["Read"])]})

    def test_a_cycle_ends_and_an_other_class_is_no_context(self):
        code = Code("namespace A;\npublic class X : Y { public void Run() { } }\npublic class Y : X { public void Go() { } }\n")
        self.assertEqual({c["name"]: c["role"] for c in code.model["components"]}, {"X": "unclassified", "Y": "unclassified"})
        code = Code({"One.cs": "namespace One;\npublic class Root : DbContext { }\n",
                     "Two.cs": "namespace Two;\npublic class Root { }\npublic class Leaf : Root { public void Run() { } }\n"})
        self.assertEqual(code.component("Leaf")["role"], "unclassified")

    def test_the_other_layers_use_the_same_contexts(self):
        source = CONTEXTS.replace("ReadOnlyShopContext : ShopContext { }", "ReadOnlyShopContext : ShopContext { public void Tidy() { } public override int SaveChanges() { Tidy(); return 0; } }") + """
public interface IOrderManager { void Place(int id); }
public class OrderManager : IOrderManager { private readonly ReadOnlyShopContext db; public void Place(int id) { if (id > 0) { db.Tidy(); } } }
"""
        code = Code(source, layers=("components", "domain", "behaviour"))
        self.assertNotIn("ReadOnlyShopContext.Tidy", json.dumps(json.loads(code.files["behaviour/code/behaviour.json"])["rules"]))
        facts = COMMANDS["domain"]._modules()[0]
        with tempfile.TemporaryDirectory() as tmp:
            (pathlib.Path(tmp) / "A.cs").write_text(source, encoding="utf-8")
            self.assertEqual([h["type"] for h in facts.scan(tmp)["save_hooks"]], ["ReadOnlyShopContext"])


class AttributeTests(unittest.TestCase):
    def code(self, attribute, usage='[LookupTable("Country")]', more=""):
        return Code("namespace Shop;\n" + attribute + "\n" + usage + """
public class Country { public int Id { get; set; } }
public class ShopContext : DbContext { public DbSet<Country> Countries { get; set; } }
public class CountryAccess { private readonly ShopContext db; public object Read() { return db.Countries.First(); } }
""" + more)

    def test_the_name_comes_from_the_constructor(self):
        body = 'public sealed class LookupTableAttribute : TableAttribute { public LookupTableAttribute(%s) : base(%s) { %s } }'
        for attribute, usage in (
                (body % ("string name", '$"t{name}"', 'Schema = "dbo";'), '[LookupTable("Country")]'),
                (body % ("string name", '$"t{name}"', 'this.Schema = "dbo";'), '[Serializable, LookupTableAttribute(name: "Country")]'),
                (body % ("string name, string schema", "name", "Schema = schema;"), '[LookupTable("tCountry", "dbo")]'),
                (body % ("", '"tCountry"', 'Schema = "dbo";'), "[LookupTable]"),
                ('public class LookupTableAttribute(string name) : TableAttribute($"t{name}");', '[LookupTable("Country", Schema = "dbo")]\n[Serializable]')):
            code = self.code(attribute, usage)
            self.assertEqual([x[:3] for x in code.links()["CountryAccess"]], [("Country", "dbo.tCountry", "declared")], attribute + usage)
            self.assertIn("LookupTableAttribute", code.link("CountryAccess")["mapping_reason"])
            self.assertEqual(code.model["mapping_gaps"], [])

    def test_a_name_that_the_code_does_not_show_is_reported_and_not_guessed(self):
        body = 'public class LookupTableAttribute : TableAttribute { public LookupTableAttribute(string name) : base(%s) { %s } }'
        for attribute, usage in ((body % ("Names.Of(name)", ""), '[LookupTable("Country")]'), (body % ('$"t{name.ToLower()}"', ""), '[LookupTable("Country")]'),
                                 (body % ('$"t{Prefix}{name}"', ""), '[LookupTable("Country")]'), (body % ('name', 'if (name == "x") { Schema = "x"; }'), '[LookupTable("Country")]'),
                                 (body % ("name", "Schema = Names.Schema;"), '[LookupTable("Country")]'), (body % ("name", ""), "[LookupTable(Names.Country)]")):
            code = self.code(attribute, usage)
            self.assertEqual(code.links(), {}, attribute + usage)
            self.assertEqual([(g["entity"], g["file"], g["line"]) for g in code.model["mapping_gaps"]], [("Country", "All.cs", 3)])
            self.assertIn("LookupTable", code.attention())
            country = next(m for m in code.model["models"] if m["name"] == "Country")
            self.assertEqual((country["entity"], country["table"]), (True, None))
            self.assertNotIn("None", code.files["components/code/models/Country.md"] + code.summary.split("## Models")[1])


class ViewMappingTests(unittest.TestCase):
    ENTITY = "namespace Shop;\npublic class Order { public int Id { get; set; } }\npublic class ShopContext : DbContext { public DbSet<Order> Orders { get; set; } }\n" \
             "public class OrderAccess { private readonly ShopContext db; public object Read() { return db.Orders.First(); } }\n"

    def check(self, kind, source, table="sales.orders", files=None):
        code = Code({"All.cs": self.ENTITY, **files})
        d = code.link("OrderAccess")
        self.assertEqual((f"{d['schema']}.{d['table']}", d["mapping_source"], d["mapping_provenance"], d["match"], d["mapping_kind"]), (table, source, "declared", "exact", kind))
        model = next(m for m in code.model["models"] if m["name"] == "Order")
        self.assertEqual((model["table"], model["mapping_kind"]), (d["table"], kind))

    SNAPSHOT = 'partial class ShopContextModelSnapshot : ModelSnapshot { void B(ModelBuilder m) { m.Entity("Shop.Order", b => { b.Property<int>("Id"); %s }); } }'
    CONFIG = "public class C : IEntityTypeConfiguration<Order> { public void Configure(EntityTypeBuilder<Order> builder) { %s } }"
    FLUENT = "public class M { void B(ModelBuilder m) { m.Entity<Order>()%s; } }"

    def test_a_view_in_each_form(self):
        self.check("view", "configuration", files={"C.cs": self.CONFIG % 'builder.ToView("orders", "sales");'})
        self.check("view", "fluent", files={"C.cs": self.FLUENT % '.HasNoKey().ToView("orders", schema: "sales")'})
        self.check("view", "snapshot", files={"Migrations/S.cs": self.SNAPSHOT % 'b.ToTable((string)null); b.ToView("orders", "sales");'})

    def test_a_table_stays_a_table(self):
        self.check("table", "configuration", files={"C.cs": self.CONFIG % 'builder.ToView("v", "sales"); builder.ToTable("orders", "sales");'})
        self.check("view", "configuration", files={"C.cs": self.CONFIG % 'builder.OwnsOne(x => x.Part, p => { p.ToTable("Orders", "ref"); }); builder.ToView("orders", "sales");'})

    def test_the_domain_layer_reads_a_filter_after_a_view(self):
        code = Code({"All.cs": self.ENTITY.replace("public int Id { get; set; }", "public int Id { get; set; } public bool IsDeleted { get; set; }"),
                     "C.cs": self.CONFIG % 'builder.ToView("orders", "sales").HasQueryFilter(x => !x.IsDeleted);'}, layers=("components", "domain"))
        self.assertIn("visibility:Order", code.files["domain/code/domain.json"])


ORDER = """namespace Shop;
[Table("orders", Schema = "sales")] public class Order { public int Id { get; set; } }
public interface IShopContext { }
"""
CONTEXT = "public class ShopContext : DbContext, IShopContext { public DbSet<Order> Orders { get; set; } }\n"


class AccessTests(unittest.TestCase):
    def one(self, access, context=CONTEXT, provenance="declared", line=5, method="Read", more="", files=None):
        code = Code({"All.cs": ORDER + context + access + "\n" + more, **(files or {})})
        self.assertEqual(code.links().get("OrderAccess"), [("Order", "sales.orders", provenance, f"All.cs:{line}", [method])], access)
        return code

    def none(self, access, context=CONTEXT, more=""):
        code = Code(ORDER + context + access + "\n" + more)
        self.assertEqual(code.links(), {}, access)
        return code

    def test_set_of_an_entity(self):
        self.one("public class OrderAccess { private readonly ShopContext context; public object Read() { return this.context.Set<Order>().First(); } }")
        self.one("public class OrderAccess(ShopContext context) { public object Read() => context.Set<Shop.Order>(); }")

    def test_set_of_a_type_parameter_gives_no_link_and_no_message(self):
        for access in ("public class OrderAccess { private readonly ShopContext c; public object Read<TEntity>() { return c.Set<TEntity>(); } }",
                       "public class OrderAccess<T> { private readonly ShopContext c; public object Read() { return c.Set<T>(); } }"):
            self.assertIn("Nothing.", self.none(access).attention())

    def test_set_of_an_unknown_entity_is_reported(self):
        code = self.none("public class OrderAccess { private readonly ShopContext c; public object Read() { return c.Set<Ghost>(); } }")
        self.assertIn("Set<Ghost>", code.attention())

    def test_a_context_behind_an_interface(self):
        access = "public class OrderAccess { private readonly IShopContext c; public object Read() { return c.%s; } }"
        for use in ("Set<Order>()", "Orders.First()"):
            code = self.one(access % use, provenance="inferred")
            self.assertIn("IShopContext", code.link("OrderAccess")["access_reason"])
            self.assertEqual(code.model["calls"], [])
            for registration in ("s.AddScoped<IShopContext, ShopContext>();", "s.AddDbContext<IShopContext, ShopContext>();"):
                self.one(access % use, more="public class Start { void Go(IServiceCollection s) { " + registration + " } }")

    def test_several_contexts_behind_an_interface(self):
        two = "public abstract class ShopContext : DbContext { public DbSet<Order> Orders { get; set; } } public class A : ShopContext, IShopContext { } public class B : ShopContext, IShopContext { }\n"
        access = "public class OrderAccess { private readonly IShopContext c; public object Read() { return c.%s; } }"
        for use in ("Set<Order>()", "Orders.First()"):
            self.assertEqual(self.one(access % use, context=two, provenance="inferred").link("OrderAccess")["context"], "ShopContext")
        apart = "public class A : DbContext, IShopContext { public DbSet<Order> Orders { get; set; } } public class B : DbContext, IShopContext { public DbSet<Order> Orders { get; set; } }\n"
        for use in ("Set<Order>()", "Orders.First()"):
            code = self.none(access % use, context=apart)
            self.assertIn("2 contexts", code.attention())

    def test_a_method_of_the_context_itself_stays_a_call(self):
        code = Code(ORDER + CONTEXT.replace("Orders { get; set; }", "Orders { get; set; } public void Rebuild() { }")
                    + "public class OrderAccess { private readonly IShopContext c; public void Read() { c.Rebuild(); c.SaveChanges(); } }")
        self.assertEqual([c["id"] for c in code.model["calls"]], ["call:OrderAccess.Read->ShopContext.Rebuild"])

    def test_a_property_that_reads_the_context(self):
        for body in ("=> this.context.Set<Order>();", "{ get { return context.Orders; } }", "{ get => context.Orders; }"):
            self.one("public class OrderAccess { private readonly ShopContext context; public IQueryable<Order> Orders " + body + " }", method="Orders")

    def test_a_generic_helper_of_the_class(self):
        helper = " private IQueryable<T> Query<T>() where T : class => context.Set<T>(); }"
        code = self.one("public class OrderAccess { private readonly ShopContext context; public IQueryable<Order> Orders => this.Query<Order>();" + helper,
                        method="Orders", provenance="inferred")
        self.assertIn("Query<Order>()", code.link("OrderAccess")["access_reason"])
        self.one("public class OrderAccess { private readonly ShopContext context; public object Read() { return Query<Order>().First(); }" + helper, provenance="inferred")
        hidden = " private IQueryable<T> Query<T>() => source.Of<T>(); }"
        self.one("public class OrderAccess { public IQueryable<Order> Orders => this.Query<Order>();" + hidden, method="Orders", provenance="inferred")
        self.none("public class OrderAccess { public object Read() { return Query<Order>(); }" + hidden)

    def test_a_context_that_the_method_makes(self):
        for make in ("using (var db = new ShopContext()) { return db.Orders.First(); }", "using var db = new ShopContext(); return db.Set<Order>();",
                     "ShopContext db = new(); return db.Orders.First();", "var db = new Shop.ShopContext(1) { X = 2 }; return db.Orders.First();"):
            self.one("public class OrderAccess { public object Read() { " + make + " } }")

    def test_a_made_context_counts_only_in_its_scope(self):
        other = "public class Line { public int Id { get; set; } } public class OtherContext : DbContext { public DbSet<Line> Lines { get; set; } public DbSet<Line> Orders { get; set; } }\n"
        code = Code(ORDER + CONTEXT + other + "public class OrderAccess { public object Read() { using (var db = new ShopContext()) { db.Orders.First(); }\n"
                    "using (var db = new OtherContext()) { return db.Orders.First(); } } }")
        self.assertEqual({(x[0], x[3]) for x in code.links()["OrderAccess"]}, {("Order", "All.cs:6"), ("Line", "All.cs:7")})
        self.none("public class OrderAccess { private readonly Box db; public object Read() { { var db = new ShopContext(); } return db.Orders; } }")

    def test_a_context_in_a_base_class(self):
        self.one("public class OrderAccess : AccessBase { public object Read() { return context.Orders.First(); } }",
                 more="public abstract class AccessBase { protected readonly ShopContext context; }")
        self.one("public class OrderAccess : AccessBase<ShopContext> { public object Read() { return Context.Set<Order>(); } }",
                 more="public abstract class AccessBase<TContext> { protected TContext Context { get; } }")
        self.one("public class OrderAccess : AccessBase { public object Read() { return Query<Order>(); } }", provenance="inferred",
                 more="public abstract class AccessBase { private readonly ShopContext context; protected IQueryable<T> Query<T>() { return context.Set<T>(); } }")

    def test_the_schema_comes_from_the_context_of_the_link(self):
        contexts = """public interface IShop { DbSet<Item> Orders { get; } }
public class Item { public int Id { get; set; } }
public class RefContext : DbContext, IShop { public DbSet<Item> Orders { get; set; } void M(ModelBuilder b) { b.HasDefaultSchema("ref"); } }
public class LeafContext : RefContext { }
public class OneAccess { private readonly IShop c; public object Read() { return c.Orders.First(); } }
public class TwoAccess { private readonly LeafContext c; public object Read() { return c.Orders.First(); } }
"""
        code = Code({"All.cs": "namespace Shop;\n" + contexts.split("public class RefContext")[0], "B.cs": "namespace Shop;\npublic class RefContext" + contexts.split("public class RefContext")[1]})
        self.assertEqual({n: x[0][:2] for n, x in code.links().items()}, {"OneAccess": ("Item", "ref.Orders"), "TwoAccess": ("Item", "ref.Orders")})

    def test_two_entities_with_one_name_and_two_tables_give_no_link(self):
        new = "namespace New;\npublic class Order { }\npublic class NewContext : DbContext { public DbSet<Order> Orders { get; set; } }\n" \
              'public class C : IEntityTypeConfiguration<Order> { void Configure(EntityTypeBuilder<Order> b) { b.ToTable("orders", "sales"); } }\n' \
              "public class NewAccess { private readonly NewContext c; public object Read() { return c.Orders; } public object More() { return c.Orders.First(); } }\n"
        old = 'namespace Old;\n[Table("%s", Schema = "%s")] public class Order { }\n'
        code = Code({"New.cs": new, "Old.cs": old % ("Orders", "dbo")})
        self.assertEqual(code.links(), {})
        self.assertIn("`Order`", code.attention())
        self.assertIn("New.Order", code.attention())
        self.assertIn("Old.Order", code.attention())
        self.assertEqual([x[:2] for x in Code({"New.cs": new, "Old.cs": old % ("orders", "sales")}).links()["NewAccess"]], [("Order", "sales.orders")])
        dto = "namespace Contracts;\npublic record Order(int Id);\n"
        self.assertEqual([x[:2] for x in Code({"New.cs": new, "Dto.cs": dto}).links()["NewAccess"]], [("Order", "sales.orders")])


class TogetherTests(unittest.TestCase):
    FILES = {
        "Data/Contexts.cs": """namespace Shop.Data;
public interface IShopContext { DbSet<T> Set<T>() where T : class; }
public abstract class BaseContext : IdentityDbContext<AppUser> { }
public abstract class ShopContext : BaseContext, IShopContext { }
public class ReadOnlyShopContext : ShopContext { }
public class ShopWriteContext : ShopContext { }
""",
        "Data/LookupTableAttribute.cs": """namespace Shop.Data;
public sealed class LookupTableAttribute : TableAttribute
{
    public LookupTableAttribute(string name) : base($"t{name}") { Schema = "dbo"; }
}
""",
        "Data/Entities.cs": """using Shop.Data;
namespace Shop.Entities;
[LookupTable("Country")]
public class Country { public int Id { get; set; } }
public class Order { public int Id { get; set; } }
public class OrderMap : IEntityTypeConfiguration<Order>
{
    public void Configure(EntityTypeBuilder<Order> builder) { builder.ToView("orders", "sales"); }
}
""",
        "Access/OrderAccess.cs": """namespace Shop.Access;
public class OrderAccess(IShopContext context)
{
    public IQueryable<Order> Orders => context.Set<Order>();
    public Country Find(int id)
    {
        return context.Set<Country>().Single(x => x.Id == id);
    }
}
""", "appsettings.json": '{"Assembly": "Shop.Access"}'}

    def test_all_forms_in_one_codebase(self):
        code = Code(self.FILES, layers=("components", "domain", "behaviour"))
        self.assertEqual(code.links(), {"OrderAccess": [("Country", "dbo.tCountry", "inferred", "Access/OrderAccess.cs:7", ["Find"]),
                                                        ("Order", "sales.orders", "inferred", "Access/OrderAccess.cs:4", ["Orders"])]})
        self.assertEqual({(d["mapping_provenance"], d["match"], d["context"]) for d in code.model["data_links"]}, {("declared", "exact", "ShopContext")})
        self.assertEqual((code.model["mapping_gaps"], code.model["unresolved"], code.model["calls"]), ([], [], []))
        self.assertEqual(code.files, Code(self.FILES, layers=("components", "domain", "behaviour")).files)


if __name__ == "__main__":
    unittest.main()
