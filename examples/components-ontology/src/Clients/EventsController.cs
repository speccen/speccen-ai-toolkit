using HarbourEvents.Managers;
using Microsoft.AspNetCore.Mvc;

namespace HarbourEvents.Clients;

[ApiController]
[Route("events")]
public class EventsController : ControllerBase
{
    private readonly IEventManager _events;

    public EventsController(IEventManager events)
    {
        _events = events;
    }

    [HttpGet("upcoming")]
    public Task<IReadOnlyList<object>> Upcoming() => _events.ListUpcoming();

    [HttpPost("{id}/publish")]
    public Task Publish(long id) => _events.Publish(id);
}
