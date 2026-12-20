using Shop.Contracts;
using Shop.Data;
using MediatR;

namespace Shop.Access;

public interface IShippingAccess
{
    Task Ship(long id);
}

public class ShippingAccess : IShippingAccess
{
    private readonly AppDbContext _db;
    private readonly IMediator _mediator;

    public ShippingAccess(AppDbContext db, IMediator mediator)
    {
        _db = db;
        _mediator = mediator;
    }

    public async Task Ship(long id)
    {
        var order = await _db.Orders.FindAsync(id);
        order!.Status = OrderStatus.Shipped;
        await _db.SaveChangesAsync();
        await _mediator.Publish(new OrderShipped(id));
    }
}
