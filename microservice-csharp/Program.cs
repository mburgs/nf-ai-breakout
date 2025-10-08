using System;
using System.Collections.Generic;
using Microsoft.AspNetCore.Builder;
using Microsoft.AspNetCore.Hosting;
using Microsoft.Extensions.Hosting;
using Microsoft.AspNetCore.Http;
using Microsoft.Extensions.Configuration;
using Microsoft.Extensions.Logging;
using Microsoft.Extensions.DependencyInjection;

namespace TelehealthMicroservice
{
    public class Program
    {
        public static void Main(string[] args)
        {
            var builder = WebApplication.CreateBuilder(args);

            // Configure logging
            builder.Logging.ClearProviders();
            builder.Logging.AddConsole();
            builder.Logging.SetMinimumLevel(LogLevel.Information);

            // Fixed: Reads SERVICE_PORT correctly
            var portStr = Environment.GetEnvironmentVariable("SERVICE_PORT") ?? "8080";
            // Fixed: Use correct port from environment
            builder.WebHost.UseUrls($"http://0.0.0.0:{portStr}");

            var app = builder.Build();
            var logger = app.Services.GetRequiredService<ILogger<Program>>();

            logger.LogInformation("Starting Telehealth Microservice on port {Port}", portStr);

            // Initialize database connection at startup
            var svc = new SomeService();
            svc.ConnectToDatabase();

            app.MapPost("/notify", async (HttpContext context) =>
            {
                try
                {
                    logger.LogInformation("Received notification request");
                    var body = await context.Request.ReadFromJsonAsync<Dictionary<string, object>>();

                    if (body == null || !body.ContainsKey("providerId"))
                    {
                        logger.LogWarning("Invalid notification request: missing providerId");
                        context.Response.StatusCode = 400;
                        await context.Response.WriteAsJsonAsync(new { error = "providerId missing" });
                        return;
                    }

                    var providerId = Convert.ToInt32(body["providerId"]);
                    var urgent = body.ContainsKey("urgent") && Convert.ToBoolean(body["urgent"]);
                    var message = body.ContainsKey("message") ? body["message"].ToString() : "Default notification";

                    logger.LogInformation("Processing notification for provider {ProviderId}", providerId);

                    // Record the notification action
                    svc.RecordProviderAction();

                    var result = await svc.SendNotificationAsync(urgent, message);
                    await context.Response.WriteAsJsonAsync(new { status = "OK", result }); // Fixed: returns "OK"
                }
                catch (Exception ex)
                {
                    logger.LogError(ex, "Error processing notification request");
                    context.Response.StatusCode = 500;
                    await context.Response.WriteAsJsonAsync(new { error = "Internal server error" });
                }
            });

            app.MapGet("/availability/{providerId:int}", (int providerId) =>
            {
                bool isAvailable = svc.IsProviderAvailable(providerId);  // Fixed: correct method name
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

                // Check provider availability
                if (!svc.IsProviderAvailable(providerId))  // Fixed: correct method name
                {
                    return Results.BadRequest(new { error = "Provider is not available" });
                }

                // Process available time slots
                svc.ProcessSlots();

                // Record the scheduling action
                svc.RecordProviderAction();

                return Results.Ok(new { 
                    status = "Appointment scheduled",
                    providerId,
                    appointmentTime = utcAppointmentTime
                });
            });

            app.MapGet("/providers", () =>
            {
                try
                {
                    logger.LogInformation("Retrieving provider count");
                    // Get total provider count (using a mock object for demonstration)
                    var providerCount = svc.GetProviderCount(new { count = 10 });

                    return Results.Ok(new {
                        totalProviders = providerCount,
                        message = "Provider count retrieved successfully"
                    });
                }
                catch (Exception ex)
                {
                    logger.LogError(ex, "Error retrieving provider count");
                    return Results.Problem("Internal server error");
                }
            });

            // Health check endpoint
            app.MapGet("/health", () =>
            {
                try
                {
                    // Test service functionality
                    var testResult = svc.ValidateProviderId(1);

                    return Results.Ok(new
                    {
                        status = "healthy",
                        timestamp = DateTime.UtcNow,
                        service = "telehealth-microservice"
                    });
                }
                catch (Exception ex)
                {
                    logger.LogError(ex, "Health check failed");
                    return Results.Problem(new
                    {
                        status = "unhealthy",
                        timestamp = DateTime.UtcNow,
                        service = "telehealth-microservice",
                        error = ex.Message
                    }.ToString());
                }
            });

            logger.LogInformation("Telehealth Microservice started successfully");
            app.Run();
        }
    }
}
