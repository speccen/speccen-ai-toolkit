using Shop.Access;
using Shop.Contracts;

namespace Shop.Managers;

public class CustomerManager
{
    private readonly ICustomerAccess _customers;

    public CustomerManager(ICustomerAccess customers)
    {
        _customers = customers;
    }

    public Task Register(RegisterCustomerRequest req) => _customers.Add(req.Email);
}
