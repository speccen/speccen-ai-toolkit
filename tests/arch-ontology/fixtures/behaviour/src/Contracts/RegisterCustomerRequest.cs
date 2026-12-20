using System.ComponentModel.DataAnnotations;

namespace Shop.Contracts;

public class RegisterCustomerRequest
{
    [EmailAddress]
    public string Email { get; set; } = "";
}
