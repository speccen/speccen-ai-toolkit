using Domain.Data;

namespace Domain.Engines;

public class ShippingEngine
{
    public decimal Quote(Order order)
    {
        switch (order.Status)
        {
            case OrderStatus.Approved:
                return 5m;
            default:
                return 0m;
        }
    }
}
