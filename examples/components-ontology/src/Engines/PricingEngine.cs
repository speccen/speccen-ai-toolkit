namespace HarbourEvents.Engines;

public interface IPricingEngine
{
    decimal Price(object ticketType, int quantity);
}

public class PricingEngine : IPricingEngine
{
    public decimal Price(object ticketType, int quantity) => quantity * 25m;
}
