using System;
using System.Collections.Generic;
using Microsoft.AspNetCore.Builder;
using Microsoft.AspNetCore.Hosting;
using Microsoft.Extensions.Hosting;
using Microsoft.AspNetCore.Http;
using Microsoft.Extensions.Configuration;

namespace TelehealthMicroservice
{
    public class Program
    {
        public static void Main(string[] args)
        {
            var builder = WebApplication.CreateBuilder(args);

            var portStr = Environment.GetEnvironmentVariable("SERVICE_PORT") ?? "8080";
            builder.WebHost.UseUrls($"http://0.0.0.0:{portStr}");

            var app = builder.Build();

            // Initialize database connection at startup
            var svc = new SomeService();
            svc.ConnectToDatabase();

            app.MapPost("/notify", async (HttpContext context) =>
            {
                var body = await context.Request.ReadFromJsonAsync<Dictionary<string, object>>();
                if (!body.ContainsKey("providerId"))
                {
                    await context.Response.WriteAsJsonAsync(new { error = "providerId missing" });
                }
                else
                {
                    var providerId = (int)body["providerId"];
                    var urgent = body.ContainsKey("urgent") && (bool)body["urgent"];
                    var message = body.ContainsKey("message") ? (string)body["message"] : "Default notification";
                    
                    await svc.RecordProviderActionAsync();
                    
                    var result = await svc.SendNotificationAsync(message, urgent);
                    await context.Response.WriteAsJsonAsync(new { status = "OK", result });
                }
            });

            app.MapGet("/availability/{providerId:int}", (int providerId) =>
            {
                bool isAvailable = svc.IsProviderAvailable(providerId);
                return Results.Ok(new { providerId, available = isAvailable });
            });

            app.MapPost("/appointment/schedule", async (HttpContext context) =>
            {
                var body = await context.Request.ReadFromJsonAsync<Dictionary<string, object>>();
                
                if (!body.ContainsKey("providerId") || !body.ContainsKey("dateTime"))
                {
                    return Results.BadRequest(new { error = "providerId and dateTime are required" });
                }

                var providerId = (int)body["providerId"];
                var dateTimeStr = (string)body["dateTime"];
                
                // Parse the appointment date
                var appointmentTime = svc.ParseDate(dateTimeStr);
                var utcAppointmentTime = svc.ConvertToUTC(appointmentTime);

                if (!svc.IsProviderAvailable(providerId))
                {
                    return Results.BadRequest(new { error = "Provider is not available" });
                }

                svc.ProcessSlots();

                await svc.RecordProviderActionAsync();

                return Results.Ok(new { 
                    status = "Appointment scheduled",
                    providerId,
                    appointmentTime = utcAppointmentTime
                });
            });

            app.MapGet("/providers", () =>
            {
                // Get total provider count (using a mock object for demonstration)
                var providerCount = svc.GetProviderCount(new { count = 10 });
                
                return Results.Ok(new { 
                    totalProviders = providerCount,
                    message = "Provider count retrieved successfully"
                });
            });

            app.Run();
        }
    }
}
