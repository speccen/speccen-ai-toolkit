namespace Shop.Engines;

public class PricingEngine
{
    public decimal Quote(int quantity, string tier) => tier == "gold" ? quantity * 9m : quantity * 10m;
}
