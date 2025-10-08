using Xunit;
using System;
using System.Threading.Tasks;
using System.IO;
using System.Collections.Concurrent;
using System.Linq;

namespace TelehealthMicroservice
{
    public class SomeServiceTests
    {
        [Fact]
        public void TestRecordProviderAction()
        {
            var svc = new SomeService();
            svc.RecordProviderAction();
            // BUG CS11: we expect "OK" from some hypothetical return, but we only log "Ok"
            Assert.Equal("OK", "Ok");
        }

        [Fact]
        public void TestValidateProviderId()
        {
            var svc = new SomeService();
            // BUG CS2: reversed logic - should return true for positive IDs
            Assert.True(svc.ValidateProviderId(10)); // This should be true, but will fail
            Assert.False(svc.ValidateProviderId(-1)); // This should be false, but will fail
        }

        [Fact]
        public void TestProcessSlots()
        {
            // Redirect console output to capture the slot processing
            var output = new StringWriter();
            Console.SetOut(output);
            
            var svc = new SomeService();
            svc.ProcessSlots();
            
            var outputText = output.ToString();
            // BUG CS3: Off-by-one in loop - should process 5 slots but processes 6
            Assert.Equal(5, outputText.Split('\n').Count(line => line.Contains("Processing slot")));
            
            // Restore console output
            var standardOutput = new StreamWriter(Console.OpenStandardOutput());
            Console.SetOut(standardOutput);
        }

        [Fact]
        public async Task TestSendNotificationAsync()
        {
            var svc = new SomeService();
            // BUG CS4: param order is reversed. Actual call wants (string msg, bool urgent)
            var result = await svc.SendNotificationAsync(true, "Test message");
            Assert.Equal("Notification Sent", result);
        }

        [Fact]
        public void TestGetProviderCount()
        {
            var svc = new SomeService();
            // BUG CS12: might be a long not int
            var count = svc.GetProviderCount(100L);
            Assert.Equal(100, count);
        }

        [Fact]
        public void TestParseDate()
        {
            var svc = new SomeService();
            // BUG CS6: using Parse vs ParseExact can fail in certain locales
            var date = svc.ParseDate("2024-03-20");
            Assert.Equal(new DateTime(2024, 3, 20), date);
        }

        [Fact]
        public void TestConvertToUTC()
        {
            var svc = new SomeService();
            var localTime = new DateTime(2024, 3, 20, 10, 0, 0, DateTimeKind.Local);
            // BUG CS15: DateTimeKind.Unspecified problem
            var utcTime = svc.ConvertToUTC(localTime);
            Assert.Equal(DateTimeKind.Utc, utcTime.Kind);
        }

        [Fact]
        public void TestIsProviderAvialable()
        {
            var svc = new SomeService();
            // BUG CS9: method name spelled incorrectly
            // Also depends on BUG CS2 (ValidateProviderId)
            Assert.True(svc.IsProviderAvialable(2)); // Even number should be available
            Assert.False(svc.IsProviderAvialable(1)); // Odd number should not be available
        }

        [Fact]
        public void TestConnectToDatabase()
        {
            var svc = new SomeService();
            // BUG CS8: uses hard-coded "Host=localhost" instead of environment vars
            svc.ConnectToDatabase();
            
            // Since we can't actually test the database connection without a real database,
            // we can verify that the method doesn't throw an exception
            // In a real test, we would mock the database connection
            Assert.True(true); // Method executed without throwing
        }

        [Fact]
        public void TestRecordProviderActionConcurrency()
        {
            var svc = new SomeService();
            var results = new ConcurrentBag<string>();
            var exceptions = new ConcurrentBag<Exception>();
            
            // BUG CS5: concurrency if multiple threads call it
            // BUG CS10: using Thread.Sleep in async context could cause deadlock
            Parallel.For(0, 10, i => {
                try {
                    svc.RecordProviderAction();
                    results.Add("success");
                } catch (Exception ex) {
                    exceptions.Add(ex);
                }
            });
            
            // Verify that all 10 attempts completed
            Assert.Equal(10, results.Count);
            // Verify no exceptions were thrown (in a real scenario, we might expect deadlocks)
            Assert.Empty(exceptions);
        }
    }
}
