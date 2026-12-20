namespace Shop.Data;

public enum OrderStatus { Draft, Placed, Paid, Shipped, Cancelled }

public class Order
{
    public long Id { get; set; }
    public long CustomerId { get; set; }
    public OrderStatus Status { get; set; }
    public decimal Total { get; set; }
}

public class Customer
{
    public long Id { get; set; }
    public string Email { get; set; } = "";
    public bool IsBlocked { get; set; }
    public bool IsVip { get; set; }
    public string Tier { get; set; } = "";
}
