using Domain.Access;
using Domain.Data;
using Domain.Engines;
using Domain.Managers;

var builder = WebApplication.CreateBuilder(args);
builder.Services.AddDbContext<AppDbContext>();
builder.Services.AddScoped<IOrderAccess, OrderAccess>();
builder.Services.AddScoped<IInvoiceAccess, InvoiceAccess>();
builder.Services.AddScoped<OrderManager>();
builder.Services.AddScoped<InvoiceManager>();
builder.Services.AddScoped<ShippingEngine>();
var app = builder.Build();
app.Run();
