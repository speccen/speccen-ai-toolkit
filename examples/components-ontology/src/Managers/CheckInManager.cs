using HarbourEvents.Access;

namespace HarbourEvents.Managers;

public interface ICheckInManager
{
    Task CheckIn(long bookingId, long sessionId);
}

public class CheckInManager : ICheckInManager
{
    private readonly IBookingAccess _bookings;
    private readonly IPersonAccess _people;

    public CheckInManager(IBookingAccess bookings, IPersonAccess people)
    {
        _bookings = bookings;
        _people = people;
    }

    public async Task CheckIn(long bookingId, long sessionId)
    {
        var holder = await _bookings.Holder(bookingId);
        await _people.Find(holder);
        await _bookings.RecordCheckIn(bookingId, sessionId);
    }
}
