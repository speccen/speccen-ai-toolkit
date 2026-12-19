using MediatR;

namespace Domain.Contracts;

public record OrderSubmitted(long OrderId) : INotification;
