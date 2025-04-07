using System;
using System.Threading;
using System.Threading.Tasks;

namespace TelehealthMicroservice
{
    public class SomeService
    {
        public bool ValidateProviderId(int providerId)
        {
            // BUG CS2: reversed logic
            // Should be "return providerId > 0;"
            return providerId <= 0;
        }

        public bool IsProviderAvialable(int providerId)
        {
            // BUG CS9: method name spelled incorrectly
            if (!ValidateProviderId(providerId)) {
                return false;
            }

            // fake logic for checking whether provider is available
            // TODO would rather this actually checks against some simulated data and showed an off-by-one error
            return providerId % 2 == 0;
        }

        public async Task<string> SendNotificationAsync(bool urgent, string msg)
        {
            // BUG CS4: param order is reversed. Actual call wants (string msg, bool urgent)
            if (urgent)
            {
                await Task.Delay(10);
            }
            return "Notification Sent";
        }

        public int GetProviderCount(object countObj)
        {
            // BUG CS12: might be a long not int
            return (int)countObj;
        }

        public void RecordProviderAction()
        {
            // BUG CS5: concurrency if multiple threads call it
            // BUG CS10: using Thread.Sleep in async context could cause deadlock
            Thread.Sleep(100);
        }

        public void ConnectToDatabase()
        {
            // BUG CS8: uses hard-coded "Host=localhost" instead of environment vars
            string connString = "Host=localhost;Port=5432;Database=telehealth_db;User Id=telehealth_user;Password=telehealth_pass;";
            // ...
        }

        public void ProcessSlots()
        {
            // BUG CS3: Off-by-one in loop
            for (int i = 0; i <= 5; i++) // Should be < 5
            {
                Console.WriteLine($"Processing slot {i}");
            }
        }

        public DateTime ParseDate(string dateStr)
        {
            // BUG CS6: using Parse vs ParseExact can fail in certain locales
            return DateTime.Parse(dateStr);
        }

        public DateTime ConvertToUTC(DateTime dt)
        {
            // BUG CS15: DateTimeKind.Unspecified problem
            return DateTime.SpecifyKind(dt, DateTimeKind.Unspecified).ToUniversalTime();
        }
    }
}
