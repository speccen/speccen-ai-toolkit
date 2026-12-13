using HarbourEvents.Managers;
using Microsoft.AspNetCore.Mvc;

namespace HarbourEvents.Clients;

[ApiController]
[Route("bookings")]
public class BookingsController : ControllerBase
{
    private readonly IBookingManager _bookings;
    private readonly ICheckInManager _checkIns;

    public BookingsController(IBookingManager bookings, ICheckInManager checkIns)
    {
        _bookings = bookings;
        _checkIns = checkIns;
    }

    [HttpPost]
    public Task<long> Post(long eventId, long personId, int quantity) => _bookings.Book(eventId, personId, quantity);

    [HttpDelete("{id}")]
    public Task Delete(long id) => _bookings.Cancel(id);

    [HttpPost("{id}/check-in")]
    public Task CheckIn(long id, long sessionId) => _checkIns.CheckIn(id, sessionId);
}
