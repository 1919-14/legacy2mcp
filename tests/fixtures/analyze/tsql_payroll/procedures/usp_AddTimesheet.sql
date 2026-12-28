-- Low-risk write: one insert.
CREATE OR ALTER PROCEDURE dbo.usp_AddTimesheet
    @EmployeeId INT,
    @WorkDate DATE,
    @Hours DECIMAL(5, 2)
AS
BEGIN
    SET NOCOUNT ON;

    INSERT INTO dbo.Timesheets (EmployeeId, WorkDate, Hours)
    VALUES (@EmployeeId, @WorkDate, @Hours);
END
GO
