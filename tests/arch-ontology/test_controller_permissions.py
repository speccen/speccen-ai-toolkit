"""Permissions at the entry of a system: the attributes and the guard clauses of the actions of controllers."""
import contextlib
import importlib.util
import io
import json
import pathlib
import tempfile
import unittest

ARCH = pathlib.Path(__file__).resolve().parents[2] / "skills" / "arch"


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


components = _load(ARCH / "arch-ontology-components" / "scripts" / "inspect_components.py", "inspect_components_cp")
behaviour = _load(ARCH / "arch-ontology-components-behaviour" / "scripts" / "inspect_behaviour.py", "inspect_behaviour_cp")

MANAGER = """
namespace Shop;
public interface IOrderManager { void Read(long id); void Edit(long id); void Cancel(long id); }
public class OrderManager : IOrderManager
{
    public void Read(long id) { }
    public void Edit(long id) { }
    public void Cancel(long id) { }
}
public interface IRights { bool CanEdit(long id); }
"""
# ASP.NET MVC: the attribute is on a base class, and one attribute is a class of the codebase
MVC = """
using System.Web.Mvc;
namespace Shop;
public class AuthorizeOrForbidAttribute : AuthorizeAttribute { }
public class AuthorizeTenantAttribute : AuthorizeOrForbidAttribute { }
[Authorize]
public class SecureController : Controller { }
public class PagesController : SecureController
{
    private readonly IOrderManager _orders;
    private readonly IRights _rights;
    public PagesController(IOrderManager orders, IRights rights) { _orders = orders; _rights = rights; }
    public ActionResult Show(long id) { _orders.Read(id); return View(); }
    [AuthorizeTenant(Level = 2)]
    public ActionResult Edit(long id)
    {
        if (!_rights.CanEdit(id)) return new HttpStatusCodeResult(HttpStatusCode.Forbidden);
        _orders.Edit(id);
        return View();
    }
    [AllowAnonymous]
    public ActionResult Cancel(long id)
    {
        if (!_rights.CanEdit(id)) throw new HttpException(403, "No.");
        _orders.Cancel(id);
        return View();
    }
    [AllowAnonymous]
    public ActionResult Help() { return View(); }
}
"""
# ASP.NET Web API: some actions have an attribute, one has none
API = """
using System.Web.Http;
namespace Shop;
public class OrdersController : ApiController
{
    private readonly IOrderManager _orders;
    private readonly IRights _rights;
    public OrdersController(IOrderManager orders, IRights rights) { _orders = orders; _rights = rights; }
    [Authorize(Roles = "Clerk,Admin")]
    public IHttpActionResult Get(long id) { _orders.Read(id); return Ok(); }
    [Authorize]
    public IHttpActionResult Put(long id)
    {
        if (!_rights.CanEdit(id))
        {
            return Unauthorized();
        }
        _orders.Edit(id);
        return Ok();
    }
    public IHttpActionResult Delete(long id)
    {
        if (!_rights.CanEdit(id)) return StatusCode(HttpStatusCode.Forbidden);
        _orders.Cancel(id);
        return Ok();
    }
    public IHttpActionResult Ping() { return Ok(); }
}
"""
# ASP.NET Core
CORE = """
using Microsoft.AspNetCore.Mvc;
namespace Shop;
[ApiController]
[Authorize(Policy = "Finance")]
public class InvoicesController : ControllerBase
{
    private readonly IOrderManager _orders;
    private readonly IRights _rights;
    public InvoicesController(IOrderManager orders, IRights rights) { _orders = orders; _rights = rights; }
    [HttpGet] public IActionResult Get(long id) { _orders.Read(id); return Ok(); }
    [HttpPut]
    public IActionResult Put(long id)
    {
        if (!_rights.CanEdit(id)) return Forbid();
        if (id < 1) return BadRequest("id");
        if (id > 9) return StatusCode(StatusCodes.Status409Conflict);
        if (id == 7) return RedirectToAction("Get");
        _orders.Edit(id);
        return Ok();
    }
}
"""


class Run:
    def __init__(self, *sources, owners=False):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            (root / "src").mkdir()
            for n, text in enumerate((MANAGER, *sources)):
                (root / "src" / f"S{n}.cs").write_text(text, encoding="utf-8")
            more = []
            if owners:  # the codebase has no managers: its controllers own the operations
                taxonomy = json.loads((ARCH / "arch-ontology-components" / "taxonomies" / "idesign.json").read_text(encoding="utf-8"))
                for role in taxonomy["roles"]:
                    role["owns_operations"] = role["name"] == "ClientApi"
                (root / "taxonomy.json").write_text(json.dumps(taxonomy), encoding="utf-8")
                more = ["--taxonomy", str(root / "taxonomy.json")]
            for step, extra in ((components, more), (behaviour, [])):
                out, err = io.StringIO(), io.StringIO()
                with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                    code = step.main([str(root / "src"), "--name", "shop", "--root", str(root), *extra])
                assert code == 0, err.getvalue()
            folder = root / ".speccen" / "architecture" / "ontology" / "behaviour" / "shop"
            self.files = {p.relative_to(folder).as_posix(): p.read_text(encoding="utf-8") for p in folder.rglob("*") if p.is_file()}
        self.model = behaviour._modules()[1].unpack(json.loads(self.files["behaviour.json"]))

    def rules(self, kind, start):
        return [r for r in self.model["rules"] if r["kind"] == kind and r["id"].split(":", 1)[1].startswith(start)]

    def says(self, action):
        """What the permission rules of an action need, without their order."""
        return sorted("anonymous" if r.get("anonymous") else r.get("condition") or r["attribute"] for r in self.rules("permission", action))

    def attention(self, *words):
        return [n for n in self.model["needs_attention"] if all(w in n for w in words)]


class ControllerPermissionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.calling, cls.owning = Run(MVC, API, CORE), Run(MVC, API, CORE, owners=True)

    def test_attributes_of_each_kind_of_controller(self):
        for run in (self.calling, self.owning):
            with self.subTest(owning=run is self.owning):
                self.assertEqual(run.says("PagesController.Show"), ["user.IsAuthenticated"])  # from the base class
                self.assertEqual(run.says("PagesController.Edit"), ["[AuthorizeTenant(Level = 2)]", "user.IsAuthenticated"])
                self.assertEqual(run.says("PagesController.Cancel"), ["anonymous"])
                self.assertEqual(run.says("OrdersController.Get"), ['user.Role == "Clerk" || user.Role == "Admin"'])
                self.assertEqual(run.says("OrdersController.Delete"), [])
                self.assertEqual(run.says("InvoicesController.Get"), ['[Authorize(Policy = "Finance")]'])

    def test_an_attribute_of_the_codebase_names_its_class(self):
        rule = next(r for r in self.calling.rules("permission", "PagesController.Edit") if r.get("attribute"))
        self.assertEqual(rule["attribute_class"], "S1.cs:5")
        self.assertIn("S1.cs:5", rule["explanation"])
        self.assertNotIn("does not show", rule["explanation"])

    def test_a_rule_of_an_action_is_on_the_operation_that_it_calls(self):
        rule = self.calling.rules("permission", "OrdersController.Get")[0]
        operation = next(g for g in rule["governs"] if g["type"] == "operation")
        self.assertEqual((operation["ref"], operation["provenance"], rule["provenance"]), ("OrderManager.Read", "inferred", "declared"))  # the link has the provenance of the call: no registration names the manager
        self.assertIn("`OrderManager.Read`", rule["explanation"])
        page = self.calling.files["operations/OrderManager.Read.md"]
        self.assertIn("OrdersController.Get", page)
        self.assertEqual(self.calling.says("PagesController.Help") + self.calling.says("OrdersController.Ping"), [])  # they reach no operation

    def test_needs_attention(self):
        for run in (self.calling, self.owning):
            with self.subTest(owning=run is self.owning):
                found = run.attention("PagesController", "AllowAnonymous")
                self.assertEqual(len(found), 1, run.model["needs_attention"])  # one line for each controller
                self.assertIn("`Cancel`", found[0])
                self.assertEqual("`Help`" in found[0], run is self.owning)
                self.assertEqual(len(run.attention("`OrdersController.Delete`", "no authorization attribute", "2 of 4")), 1, run.model["needs_attention"])
                self.assertEqual(run.attention("InvoicesController", "no authorization attribute"), [])

    def test_guard_clauses_show_the_http_answer(self):
        for run in (self.calling, self.owning):
            with self.subTest(owning=run is self.owning):
                answers = {(r["id"].split(":", 1)[1].split("#")[0], r["condition"]): r.get("answer") for r in run.rules("reject", "")}
                check = "!_rights.CanEdit(id)"
                self.assertEqual(answers, {
                    ("PagesController.Edit", check): 403, ("PagesController.Cancel", check): 403, ("OrdersController.Put", check): 401,
                    ("OrdersController.Delete", check): 403, ("InvoicesController.Put", check): 403, ("InvoicesController.Put", "id < 1"): 400,
                    ("InvoicesController.Put", "id > 9"): 409, ("InvoicesController.Put", "id == 7"): None})
        rule = self.calling.rules("reject", "OrdersController.Put")[0]
        self.assertIn("The caller gets the HTTP answer 401 (Unauthorized).", rule["explanation"])
        self.assertIn("OrdersController.Put", self.calling.files["operations/OrderManager.Edit.md"])

    def test_a_guard_of_an_action_without_a_later_component_call(self):
        source = API.replace("_orders.Cancel(id);", "Remember(id);").replace("public IHttpActionResult Ping()", "private void Remember(long id) { }\n    public IHttpActionResult Ping()")
        rules = Run(source, owners=True).rules("reject", "OrdersController.Delete")
        self.assertEqual([(r["answer"], r["stops"]) for r in rules], [(403, [])])
        self.assertIn("OrdersController.Delete", [g["ref"] for g in rules[0]["governs"]])
        self.assertEqual(Run(source).rules("reject", "OrdersController.Delete"), [])  # it reaches no operation
        other = source.replace("StatusCode(HttpStatusCode.Forbidden)", "BadRequest()")
        self.assertEqual(Run(other, owners=True).rules("reject", "OrdersController.Delete"), [])

    def test_two_controllers_with_one_name_do_not_share_their_attributes(self):
        one = """
namespace Shop.%s;
%s
public class OrdersController : ApiController
{
    private readonly IOrderManager _orders;
    public OrdersController(IOrderManager orders) { _orders = orders; }
    public IHttpActionResult %s(long id) { _orders.Read(id); return Ok(); }
}
"""
        for first, second in (("A", "B"), ("B", "A")):
            run = Run(one % (first, "[AllowAnonymous]", "Look"), one % (second, "[Authorize]", "Get"))
            found = {r["operation"]: "anonymous" if r.get("anonymous") else r["condition"] for r in run.rules("permission", "")}
            right = {"OrdersController.Look": "anonymous", "OrdersController.Get": "user.IsAuthenticated"}
            self.assertTrue(found and found.items() <= right.items(), found)  # the components layer keeps one class for each name

    def test_different_answers_for_one_check(self):
        found = self.calling.attention("CanEdit", "401", "403")
        self.assertEqual(len(found), 1, self.calling.model["needs_attention"])
        self.assertIn("S2.cs:14", found[0])
        self.assertEqual(Run(CORE).attention("CanEdit"), [])


if __name__ == "__main__":
    unittest.main()
