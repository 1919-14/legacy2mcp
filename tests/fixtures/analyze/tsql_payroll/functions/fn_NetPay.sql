CREATE FUNCTION dbo.fn_NetPay (@PayslipId INT)
RETURNS DECIMAL(10, 2)
AS
BEGIN
    DECLARE @net DECIMAL(10, 2);

    SELECT @net = Gross - Tax FROM dbo.Payslips WHERE PayslipId = @PayslipId;
    RETURN @net;
END
GO
