using System.ComponentModel.DataAnnotations;

namespace Shop.Contracts;

public class PlaceOrderRequest
{
    [Required]
    public long CustomerId { get; set; }

    [Range(1, 100)]
    public int Quantity { get; set; }
}
