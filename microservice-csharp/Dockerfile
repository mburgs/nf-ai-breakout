FROM mcr.microsoft.com/dotnet/sdk:6.0 AS build
WORKDIR /app

# Copy only the .csproj first
COPY TelehealthMicroservice.csproj ./
RUN dotnet nuget locals all --clear
RUN dotnet restore TelehealthMicroservice.csproj --force

# Then copy the rest
COPY . ./
RUN dotnet build TelehealthMicroservice.csproj -c Release --no-restore

FROM build AS publish
RUN dotnet publish TelehealthMicroservice.csproj -c Release -o /app/publish

FROM mcr.microsoft.com/dotnet/aspnet:6.0
WORKDIR /app
COPY --from=publish /app/publish .
EXPOSE 8080
ENTRYPOINT ["dotnet", "TelehealthMicroservice.dll"]
