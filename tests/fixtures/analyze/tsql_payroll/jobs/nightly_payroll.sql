USE [msdb]
GO
DECLARE @jobId BINARY(16), @ReturnCode INT = 0;

EXEC @ReturnCode = msdb.dbo.sp_add_job
    @job_name = N'Nightly payroll',
    @job_id = @jobId OUTPUT;

EXEC @ReturnCode = msdb.dbo.sp_add_jobstep
    @job_id = @jobId,
    @step_name = N'Run payroll',
    @step_id = 1,
    @subsystem = N'TSQL',
    @command = N'DECLARE @today DATE = GETDATE();
EXEC dbo.usp_RunPayroll @PeriodEnd = @today;',
    @database_name = N'Payroll';

EXEC @ReturnCode = msdb.dbo.sp_add_jobstep
    @job_id = @jobId,
    @step_name = N'Archive files',
    @step_id = 2,
    @subsystem = N'CmdExec',
    @command = N'D:\payroll\archive.cmd';
GO
