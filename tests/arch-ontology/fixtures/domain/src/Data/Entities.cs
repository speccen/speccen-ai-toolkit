using System.ComponentModel.DataAnnotations;

namespace Domain.Data;

public enum OrderStatus { Draft, Submitted, Approved, Closed, Cancelled }

public class Order
{
    public long Id { get; set; }
    public OrderStatus Status { get; set; } = OrderStatus.Draft;
    public DateTimeOffset? ClosedAt { get; set; }
    public decimal Total { get; set; }
    public decimal Paid { get; set; }
    public bool IsDeleted { get; set; }
    public DateTimeOffset ModifiedAt { get; set; }
    [Timestamp]
    public byte[] RowVersion { get; set; } = Array.Empty<byte>();
    public List<OrderLine> Lines { get; set; } = new();
}

public class OrderLine
{
    public long Id { get; set; }
    public long OrderId { get; set; }
    public int Quantity { get; set; }
}

public class Invoice
{
    public long Id { get; set; }
    public string StatusCode { get; set; } = "";
    public decimal Amount { get; set; }
}
