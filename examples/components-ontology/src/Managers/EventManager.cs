using HarbourEvents.Access;
using HarbourEvents.Contracts;
using HarbourEvents.Utilities;

namespace HarbourEvents.Managers;

public interface IEventManager
{
    Task<IReadOnlyList<SessionSummaryDto>> ListUpcoming();
    Task Publish(long eventId);
}

public class EventManager : IEventManager
{
    private readonly IEventAccess _events;
    private readonly IClockUtility _clock;

    public EventManager(IEventAccess events, IClockUtility clock)
    {
        _events = events;
        _clock = clock;
    }

    public Task<IReadOnlyList<SessionSummaryDto>> ListUpcoming() => _events.SessionsAfter(_clock.Now());

    public Task Publish(long eventId) => _events.SetStatus(eventId, "published");
}
