using HarbourEvents.Contracts;
using HarbourEvents.Data;

namespace HarbourEvents.Access;

public interface IEventAccess
{
    Task<object> CheapestTicketType(long eventId);
    Task<IReadOnlyList<SessionSummaryDto>> SessionsAfter(DateTimeOffset moment);
    Task SetStatus(long eventId, string status);
    Task<IReadOnlyList<long>> FreeSeats(long bookingId);
}

public class EventAccess : IEventAccess
{
    private readonly HarbourDbContext _db;

    public EventAccess(HarbourDbContext db)
    {
        _db = db;
    }

    public async Task<object> CheapestTicketType(long eventId) =>
        await _db.TicketTypes.Where(t => t.EventId == eventId).OrderBy(t => t.Price).FirstAsync();

    public async Task<IReadOnlyList<SessionSummaryDto>> SessionsAfter(DateTimeOffset moment) =>
        await _db.Sessions.Where(s => s.StartsAt > moment)
            .Select(s => new SessionSummaryDto(s.Id, s.Title, s.StartsAt, null)).ToListAsync();

    public async Task SetStatus(long eventId, string status)
    {
        var ev = await _db.Events.FindAsync(eventId);
        ev!.StatusCode = status;
        await _db.SaveChangesAsync();
    }

    public async Task<IReadOnlyList<long>> FreeSeats(long bookingId)
    {
        var speakers = _db.Speakers.Count();
        return await _db.Seats.Where(s => s.Accessible).Select(s => s.Id).ToListAsync();
    }
}
