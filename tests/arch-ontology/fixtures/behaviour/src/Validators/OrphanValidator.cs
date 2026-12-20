using FluentValidation;
using Shop.Contracts;

namespace Shop.Validators;

public class OrphanValidator : AbstractValidator<OrphanRequest>
{
    public OrphanValidator()
    {
        RuleFor(x => x.Code).NotEmpty();
    }
}
