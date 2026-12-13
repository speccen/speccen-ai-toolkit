using Fixture.Access;

namespace Fixture.Engines
{
    public interface IPricingEngine
    {
        decimal Price(int eventId);
    }

    public partial class PricingEngine : IPricingEngine
    {
        private readonly IVenueAccess _venues;

        public PricingEngine(IVenueAccess venues)
        {
            _venues = venues;
        }

        public decimal Price(int eventId)
        {
            var venue = _venues.Get(eventId).Result;
            return Surcharge(venue);
        }
    }
}
