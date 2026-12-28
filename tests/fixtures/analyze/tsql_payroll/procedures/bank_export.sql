-- Linked-server write, an HTTP call through OLE Automation and a shell command.
CREATE PROCEDURE dbo.usp_ExportToBank
    @PeriodEnd DATE
AS
BEGIN
    DECLARE @http INT, @cmd VARCHAR(500);

    INSERT INTO [BANKSRV].[Payments].[dbo].[Inbound] (EmployeeId, Amount)
    SELECT EmployeeId, Gross FROM dbo.Payslips WHERE PeriodEnd = @PeriodEnd;

    EXEC sp_OACreate 'MSXML2.ServerXMLHTTP', @http OUT;
    EXEC sp_OAMethod @http, 'open', NULL, 'POST', 'https://bank.example.com/batches', false;
    EXEC sp_OAMethod @http, 'send';
    EXEC sp_OADestroy @http;

    SET @cmd = 'copy D:\payroll\batch.csv \\bankshare\in';
    EXEC master..xp_cmdshell @cmd, no_output;
END
GO

-- Dynamic SQL: what it runs isn't visible here.
CREATE PROCEDURE dbo.usp_SearchEmployees
    @Filter NVARCHAR(200)
AS
BEGIN
    DECLARE @sql NVARCHAR(MAX) = N'SELECT * FROM dbo.Employees WHERE ' + @Filter;
    EXEC (@sql);
END
GO
