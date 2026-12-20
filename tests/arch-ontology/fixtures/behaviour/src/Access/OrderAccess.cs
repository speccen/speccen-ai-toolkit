using Shop.Contracts;
using Shop.Data;

namespace Shop.Access;

public interface IOrderAccess
{
    Task<Order> Create(long customerId, decimal total);
    Task Cancel(long id);
}

public class OrderAccess : IOrderAccess
{
    private readonly AppDbContext _db;

    public OrderAccess(AppDbContext db)
    {
        _db = db;
    }

    public async Task<Order> Create(long customerId, decimal total)
    {
        var order = new Order { CustomerId = customerId, Total = total, Status = OrderStatus.Placed };
        _db.Orders.Add(order);
        await _db.SaveChangesAsync();
        return order;
    }

    public async Task Cancel(long id)
    {
        var order = await _db.Orders.FindAsync(id);
        order!.Status = OrderStatus.Cancelled;
        await _db.SaveChangesAsync();
    }
}
