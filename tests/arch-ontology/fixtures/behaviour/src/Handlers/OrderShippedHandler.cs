using MediatR;
using Shop.Access;
using Shop.Contracts;

namespace Shop.Handlers;

public class OrderShippedHandler : INotificationHandler<OrderShipped>
{
    private readonly IMailAccess _mail;

    public OrderShippedHandler(IMailAccess mail)
    {
        _mail = mail;
    }

    public Task Handle(OrderShipped notification, CancellationToken cancellationToken) => _mail.Send(notification.OrderId);
}
