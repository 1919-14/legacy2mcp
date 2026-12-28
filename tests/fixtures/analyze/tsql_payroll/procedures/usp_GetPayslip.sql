SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO
-- Read-only: one employee's payslip for a period.
CREATE PROCEDURE [dbo].[usp_GetPayslip]
    @EmployeeId INT,
    @PeriodEnd DATE = NULL
AS
BEGIN
    SET NOCOUNT ON;

    SELECT p.PayslipId, p.PeriodEnd, dbo.fn_NetPay(p.PayslipId) AS NetPay
    FROM dbo.Payslips AS p
    INNER JOIN dbo.Employees AS e ON e.EmployeeId = p.EmployeeId
    WHERE p.EmployeeId = @EmployeeId
      AND p.PeriodEnd = ISNULL(@PeriodEnd, p.PeriodEnd);
END
GO
