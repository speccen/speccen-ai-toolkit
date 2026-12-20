using MediatR;

namespace Shop.Contracts;

public record OrderShipped(long OrderId) : INotification;
