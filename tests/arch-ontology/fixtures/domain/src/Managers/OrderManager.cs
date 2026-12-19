using Domain.Access;
using Domain.Data;

namespace Domain.Managers;

public class OrderManager
{
    private readonly IOrderAccess _access;

    public OrderManager(IOrderAccess access)
    {
        _access = access;
    }

    public Task Submit(long id) => _access.Submit(id);

    public Task Approve(long id) => _access.SetStatus(id, OrderStatus.Approved);

    public Task Reopen(long id, OrderStatus s) => _access.SetStatus(id, s);

    public Task Close(long id) => _access.Close(id);
}
