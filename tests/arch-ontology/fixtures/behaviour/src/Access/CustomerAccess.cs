using Shop.Contracts;
using Shop.Data;

namespace Shop.Access;

public interface ICustomerAccess
{
    Task<Customer> Get(long id);
    Task Add(string email);
}

public class CustomerAccess : ICustomerAccess
{
    private readonly AppDbContext _db;

    public CustomerAccess(AppDbContext db)
    {
        _db = db;
    }

    public async Task<Customer> Get(long id) => (await _db.Customers.FindAsync(id))!;

    public async Task Add(string email)
    {
        _db.Customers.Add(new Customer { Email = email });
        await _db.SaveChangesAsync();
    }
}
