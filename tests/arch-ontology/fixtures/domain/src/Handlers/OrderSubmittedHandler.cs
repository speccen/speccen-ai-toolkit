using Domain.Contracts;
using MediatR;

namespace Domain.Handlers;

public class OrderSubmittedHandler : INotificationHandler<OrderSubmitted>
{
    public Task Handle(OrderSubmitted notification, CancellationToken cancellationToken) => Task.CompletedTask;
}
