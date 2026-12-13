using Fixture.Managers;

namespace Fixture.Engines;

public interface IAuditEngine
{
    void Record(string what);
}

public class AuditEngine(IBookingManager bookings) : IAuditEngine
{
    public void Record(string what)
    {
        bookings.Book(0);
    }
}
