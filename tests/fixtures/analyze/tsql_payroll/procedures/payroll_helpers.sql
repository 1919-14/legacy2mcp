CREATE PROCEDURE dbo.usp_PurgeDraftPayslips
    @PeriodEnd DATE
AS
BEGIN
    DELETE p
    FROM dbo.Payslips AS p
    WHERE p.PeriodEnd = @PeriodEnd AND p.Status = 'draft';
END
GO

CREATE PROCEDURE dbo.usp_NotifyPayrollTeam
    @PeriodEnd DATE
AS
BEGIN
    DECLARE @body NVARCHAR(200) = N'Payroll finished for ' + CONVERT(NVARCHAR(10), @PeriodEnd, 120);

    EXEC msdb.dbo.sp_send_dbmail
        @profile_name = N'Payroll',
        @recipients = N'payroll@example.com',
        @subject = N'Payroll run',
        @body = @body;
END
GO
