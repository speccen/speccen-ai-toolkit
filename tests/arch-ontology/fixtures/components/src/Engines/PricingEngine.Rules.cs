namespace Fixture.Engines
{
    public partial class PricingEngine
    {
        private PriceCache _cache = new(0m);

        public decimal Surcharge(object venue) => 1.5m;
    }

    // Used only inside the Engine: never crosses a component boundary, so it is not a model.
    internal record PriceCache(decimal Last);
}
