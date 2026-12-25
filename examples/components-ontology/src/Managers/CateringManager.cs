using HarbourEvents.Access;
using HarbourEvents.Contracts;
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
}

/// <summary>Orders the meals of an event. The class shows what the behaviour layer says about faults and permissions.</summary>
public class CateringManager : ICateringManager
{
    private readonly ICateringAccess _catering;
    private readonly IMailAccess _mail;
    private readonly ILogger<CateringManager> _logger;

    public CateringManager(ICateringAccess catering, IMailAccess mail, ILogger<CateringManager> logger)
    {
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
}
