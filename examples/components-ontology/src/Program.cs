using HarbourEvents.Access;
using HarbourEvents.Data;
using HarbourEvents.Engines;
using HarbourEvents.Managers;
using HarbourEvents.Utilities;

var builder = WebApplication.CreateBuilder(args);

builder.Services.AddDbContext<HarbourDbContext>();
builder.Services.AddScoped<IBookingManager, BookingManager>();
builder.Services.AddScoped<IEventManager, EventManager>();
builder.Services.AddScoped<IBillingManager, BillingManager>();
builder.Services.AddScoped<ICheckInManager, CheckInManager>();
builder.Services.AddScoped<IPricingEngine, PricingEngine>();
builder.Services.AddScoped<IInvoicingEngine, InvoicingEngine>();
builder.Services.AddScoped<IBookingAccess, BookingAccess>();
builder.Services.AddScoped<IEventAccess, EventAccess>();
builder.Services.AddScoped<IBillingAccess, BillingAccess>();
builder.Services.AddScoped<IPersonAccess, PersonAccess>();
builder.Services.AddSingleton<IClockUtility, ClockUtility>();
builder.Services.AddHttpClient("PaymentGateway", client =>
{
    client.BaseAddress = new Uri("https://api.payments.example/v1/");
});
builder.Services.AddHttpClient<IMailAccess, MailAccess>();
builder.Services.AddScoped<ICateringManager, CateringManager>();
builder.Services.AddHttpClient<ICateringAccess, CateringAccess>(client =>
{
    client.BaseAddress = new Uri("https://api.caterer.example/v1/");
});

var app = builder.Build();
app.MapControllers();
app.Run();
