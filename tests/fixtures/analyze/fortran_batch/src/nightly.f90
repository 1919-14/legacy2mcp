program nightly_batch
  use billing
  implicit none
  integer :: policy_id
  real :: premium

  policy_id = 42
  call read_policy(policy_id, premium)
  call write_reserve(policy_id, 12500.0)
  call void_policy(policy_id)
  call dispatch_alert(policy_id)
end program nightly_batch
