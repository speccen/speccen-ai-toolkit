using Shop.Access;
using Shop.Contracts;
using Shop.Data;
using Shop.Engines;

namespace Shop.Managers;

public class OrderManager
{
    private readonly ICustomerAccess _customers;
    private readonly IOrderAccess _orders;
    private readonly IPaymentAccess _payments;
    private readonly IReviewAccess _reviews;
    private readonly IVipDeskAccess _vipDesk;
    private readonly IMailAccess _mail;
    private readonly IShippingAccess _shipping;
    private readonly IAuditAccess _audit;
    private readonly PricingEngine _pricing;

    public OrderManager(ICustomerAccess customers, IOrderAccess orders, IPaymentAccess payments, IReviewAccess reviews,
        IVipDeskAccess vipDesk, IMailAccess mail, IShippingAccess shipping, IAuditAccess audit, PricingEngine pricing)
    {
        _customers = customers;
        _orders = orders;
        _payments = payments;
        _reviews = reviews;
        _vipDesk = vipDesk;
        _mail = mail;
        _shipping = shipping;
        _audit = audit;
        _pricing = pricing;
    }

    public async Task<Order?> Place(PlaceOrderRequest req)
    {
        if (req.Quantity > 50) throw new ArgumentException("too many");
        Customer customer = await _customers.Get(req.CustomerId);
        if (customer.IsBlocked) return null;
        var price = _pricing.Quote(req.Quantity, customer.Tier);
        Order order = await _orders.Create(req.CustomerId, price);
        try
        {
            await _payments.Charge(order.Id, price);
        }
        catch (PaymentFailedException)
        {
            await _orders.Cancel(order.Id);
            throw;
        }
        if (order.Total > 1000)
        {
            await _reviews.Flag(order.Id);
        }
        if (customer.IsVip)
            await _vipDesk.Notify(order.Id);
        else
            await _mail.Send(order.Id);
        await Fulfil(order);
        try
        {
            await _audit.Log(order.Id);
        }
        catch (Exception)
        {
        }
        return order;
    }

    public async Task Fulfil(Order order)
    {
        switch (order.Status)
        {
            case OrderStatus.Paid:
                await _shipping.Ship(order.Id);
                break;
            case OrderStatus.Draft:
                await _orders.Cancel(order.Id);
                break;
        }
    }
}
