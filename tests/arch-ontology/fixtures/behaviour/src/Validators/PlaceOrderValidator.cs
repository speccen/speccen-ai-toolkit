using FluentValidation;
using Shop.Contracts;

namespace Shop.Validators;

public class PlaceOrderValidator : AbstractValidator<PlaceOrderRequest>
{
    public PlaceOrderValidator()
    {
        RuleFor(x => x.Quantity).GreaterThan(0);
    }
}
