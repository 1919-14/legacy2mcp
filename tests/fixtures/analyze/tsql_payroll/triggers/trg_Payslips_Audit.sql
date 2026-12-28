CREATE TRIGGER dbo.trg_Payslips_Audit
ON dbo.Payslips
AFTER UPDATE, DELETE
AS
BEGIN
    SET NOCOUNT ON;

    INSERT INTO dbo.PayslipAudit (PayslipId, OldGross, ChangedAt)
    SELECT PayslipId, Gross, SYSUTCDATETIME() FROM deleted;
END
GO
