! Reserve batch jobs shared by the nightly program and the actuarial CLI.
module billing
  implicit none
  private
  public :: read_policy, write_reserve, void_policy, dispatch_alert
contains
  subroutine read_policy(policy_id, premium)
    integer, intent(in) :: policy_id
    real, intent(out) :: premium

    open(unit=10, file='data/policies.csv', status='old', action='read')
    read(10, *) policy_id, premium
    close(10)
  end subroutine read_policy

  subroutine write_reserve(policy_id, amount)
    integer, intent(in) :: policy_id
    real, intent(in) :: amount
    integer :: unit

    open(newunit=unit, file='out/reserves.dat', status='replace', action='write')
    write(unit, '(I8,F12.2)') policy_id, amount
    close(unit)
    call run_archive()
  end subroutine write_reserve

  subroutine run_archive()
    call system('gzip -f out/reserves.dat')
  end subroutine run_archive

  subroutine void_policy(policy_id)
    integer, intent(in) :: policy_id
    call delete_reserve(policy_id)
  end subroutine void_policy

  subroutine delete_reserve(policy_id)
    integer, intent(in) :: policy_id
    EXEC SQL DELETE FROM reserves WHERE policy_id = :policy_id END-EXEC
  end subroutine delete_reserve

  subroutine dispatch_alert(policy_id)
    integer, intent(in) :: policy_id
    call notify_actuary(policy_id)
  end subroutine dispatch_alert

  subroutine notify_actuary(policy_id)
    integer, intent(in) :: policy_id
    call execute_command_line('curl -X POST https://hooks.example.com/reserves')
  end subroutine notify_actuary
end module billing
