-- High-risk: the delete and the email are in the helpers it calls.
CREATE PROCEDURE dbo.usp_RunPayroll
    @PeriodEnd DATE
AS
BEGIN
    SET NOCOUNT ON;

    BEGIN TRY
        BEGIN TRANSACTION;

        EXEC dbo.usp_PurgeDraftPayslips @PeriodEnd = @PeriodEnd;

        INSERT INTO dbo.Payslips (EmployeeId, PeriodEnd, Gross)
        SELECT t.EmployeeId, @PeriodEnd, SUM(t.Hours) * MAX(e.HourlyRate)
        FROM dbo.Timesheets AS t
        INNER JOIN dbo.Employees AS e ON e.EmployeeId = t.EmployeeId
        GROUP BY t.EmployeeId;

        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
        THROW;
    END CATCH

    EXEC usp_NotifyPayrollTeam @PeriodEnd;
END
GO
