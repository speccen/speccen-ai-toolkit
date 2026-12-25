using HarbourEvents.Access;
using HarbourEvents.Contracts;
using MediatR;
using Microsoft.AspNetCore.Authorization;

namespace HarbourEvents.Managers;

public interface ICateringManager
{
    [AllowAnonymous]
    Task<IReadOnlyList<string>> Menus();

    [Authorize]
    Task<Outcome<CateringOrder>> Order(CateringOrder order);

    [Authorize(Roles = "Planner")]
    Task<Outcome<CateringOrder>> ChangeMenu(long eventId, string menu);

    // On purpose: this operation has no authorization attribute, and the other operations have one.
    Task Repeat(long eventId, long nextEventId);

    [Authorize(Roles = "Planner")]
    Task RepeatForSeason(long eventId, IReadOnlyList<long> nextEventIds);
}

/// <summary>The meals of a season are ordered.</summary>
public record SeasonOrdered(long EventId) : INotification;

/// <summary>Sends the notice of a season to the caterer.</summary>
public class SeasonOrderedHandler : INotificationHandler<SeasonOrdered>
{
    private readonly IMailAccess _mail;

    public SeasonOrderedHandler(IMailAccess mail)
    {
        _mail = mail;
    }

    public async Task Handle(SeasonOrdered notification, CancellationToken cancellationToken)
    {
        await _mail.SendCateringNotice(notification.EventId);
    }
}

/// <summary>Compares a menu with the menus of the caterer. It gets the component from its caller.</summary>
public static class MenuCheck
{
    public static async Task EnsureOffered(string menu, ICateringAccess catering)
    {
        var menus = await catering.Menus();
        if (!menus.Contains(menu))
            throw new InvalidOperationException("The caterer does not offer this menu.");
    }
}

/// <summary>Orders the meals of an event. The class shows what the behaviour layer says about faults and permissions.</summary>
public class CateringManager : ICateringManager
{
    private readonly ICateringAccess _catering;
    private readonly IMailAccess _mail;
    private readonly Lazy<IEventAccess> _events;
    private readonly IPublisher _publisher;
    private readonly ILogger<CateringManager> _logger;

    public CateringManager(ICateringAccess catering, IMailAccess mail, Lazy<IEventAccess> events, IPublisher publisher, ILogger<CateringManager> logger)
    {
        _events = events;
        _publisher = publisher;
        _catering = catering;
        _mail = mail;
        _logger = logger;
    }

    public Task<IReadOnlyList<string>> Menus() => this._catering.Menus();

    public async Task<Outcome<CateringOrder>> Order(CateringOrder order)
    {
        var saved = await this._catering.Save(order);
        if (saved.IsFault)
            return saved.Fault!;

        try
        {
            await this._mail.SendCateringNotice(order.EventId);
        }
        catch (HttpRequestException e)
        {
            // On purpose: the order stays valid when the mail fails.
            _logger.LogWarning(e, "No notice for event {EventId}", order.EventId);
        }

        return saved;
    }

    public async Task<Outcome<CateringOrder>> ChangeMenu(long eventId, string menu)
    {
        var found = await this._catering.Find(eventId);
        if (found.IsFault)
            return found.Fault!;

        var saved = await this._catering.Save(found.Value! with { Menu = menu });
        if (saved.IsFault)
            return CateringFault.MenuNotAvailable;

        return saved;
    }

    public async Task Repeat(long eventId, long nextEventId)
    {
        var found = await this._catering.Find(eventId);
        if (found.IsFault)
            throw new InvalidOperationException("There is no order to repeat.");

        // On purpose: nobody looks at the result, so a lost order looks like a success.
        await this._catering.Save(found.Value! with { EventId = nextEventId });
    }

    // This operation shows each kind of step in its sequence diagram: a call that the components layer does not record
    // (through `Lazy<T>.Value`), a stop, a method of another class, a loop, a method of this class, and an event.
    public async Task RepeatForSeason(long eventId, IReadOnlyList<long> nextEventIds)
    {
        var seats = await _events.Value.FreeSeats(eventId);
        if (seats.Count == 0)
            return;

        var order = await this._catering.Find(eventId);
        if (order.IsFault)
            throw new InvalidOperationException("There is no order to repeat.");

        await MenuCheck.EnsureOffered(order.Value!.Menu, this._catering);

        foreach (var nextEventId in nextEventIds)
            await Repeat(eventId, nextEventId);

        if (nextEventIds.Count > 1)
            await _publisher.Publish(new SeasonOrdered(eventId));
    }
}
