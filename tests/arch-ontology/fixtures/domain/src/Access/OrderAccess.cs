using Domain.Contracts;
using Domain.Data;
using MediatR;

namespace Domain.Access;

public interface IOrderAccess
{
    Task Submit(long id);
    Task SetStatus(long id, OrderStatus status);
    Task Close(long id);
}

public class OrderAccess : IOrderAccess
{
    private readonly AppDbContext _db;
    private readonly IMediator _mediator;

    public OrderAccess(AppDbContext db, IMediator mediator)
    {
        _db = db;
        _mediator = mediator;
    }

    public async Task Submit(long id)
    {
        var order = await _db.Orders.FindAsync(id);
        if (order!.Status != OrderStatus.Draft) throw new InvalidOperationException("only a draft can be submitted");
        order.Status = OrderStatus.Submitted;
        await _db.SaveChangesAsync();
        await _mediator.Publish(new OrderSubmitted(id));
    }

    public async Task SetStatus(long id, OrderStatus status)
    {
        var order = await _db.Orders.FindAsync(id);
        order!.Status = status;
        await _db.SaveChangesAsync();
    }

    public async Task Close(long id)
    {
        var order = await _db.Orders.FindAsync(id);
        if (order!.Paid < order.Total) throw new InvalidOperationException("an unpaid order cannot be closed");
        order.Status = OrderStatus.Closed;
        order.ClosedAt = DateTimeOffset.UtcNow;
        await _db.SaveChangesAsync();
    }
}
