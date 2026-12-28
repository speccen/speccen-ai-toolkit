"""Tests for a library class with one derived class in the source, and for the domain link on a behaviour page."""
import pathlib
import unittest
import importlib.util

HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("table_links_for_library", HERE / "test_table_links.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
Code = module.Code


def calls(code):
    return {f"{c['from']}->{c['to']}" for c in code.model["calls"]}


class LibraryClassTests(unittest.TestCase):
    MANAGER = "namespace Shop;\npublic class OrderManager\n{\n    private readonly TYPE _x;\n    public OrderManager(TYPE x) { _x = x; }\n    public void Place(int id) { _x.Add(id); }\n}\n"

    def of(self, field, more):
        return Code({"All.cs": self.MANAGER.replace("TYPE", field) + more})

    def test_a_library_class_is_not_its_derived_class(self):
        code = self.of("MemoryCache", "public class ShopCache : MemoryCache { public void Add(int id) { } }\n")
        self.assertEqual(calls(code), set())
        self.assertEqual(code.model["unresolved"], [])

    def test_a_base_class_in_the_source_still_gives_its_only_class(self):
        code = self.of("CacheBase", "public abstract class CacheBase { public abstract void Add(int id); }\npublic class ShopCache : CacheBase { public override void Add(int id) { } }\n")
        self.assertTrue(any(c.startswith("OrderManager.Place->") for c in calls(code)), calls(code))

    def test_an_interface_still_gives_its_only_class(self):
        for more in ("public interface ICache { void Add(int id); }\n", ""):  # with and without the interface in the source
            code = self.of("ICache", more + "public class ShopCache : ICache { public void Add(int id) { } }\n")
            self.assertEqual(calls(code), {"OrderManager.Place->ShopCache.Add"}, more)


class DomainLinkTests(unittest.TestCase):
    FILES = {"All.cs": """
namespace Shop;
public class Order { public int Id { get; set; } public string Status { get; set; } }
public class ShopContext : DbContext { public DbSet<Order> Orders { get; set; } }
public class OrderAccess
{
    private readonly ShopContext _db;
    public OrderAccess(ShopContext db) { _db = db; }
    public void Save(Order order) { if (order.Status == "Draft") { order.Status = "Placed"; } _db.Orders.Add(order); }
}
public class OrderManager
{
    private readonly OrderAccess _orders;
    public OrderManager(OrderAccess orders) { _orders = orders; }
    public void Place(Order order) { _orders.Save(order); }
}
""", "appsettings.json": '{"Prefix": "/shopfloor"}'}

    def test_a_page_with_a_domain_rule_in_play_is_no_leak(self):
        code = Code(self.FILES, layers=("components", "domain", "behaviour"), name="shopfloor")
        page = code.files["behaviour/shopfloor/operations/OrderManager.Place.md"]
        self.assertIn("The domain rules are on the entity pages in", page)
        self.assertIn("](../../../domain/shopfloor/entities/)", page)


if __name__ == "__main__":
    unittest.main()
