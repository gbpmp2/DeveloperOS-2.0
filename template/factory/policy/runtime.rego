package main
import rego.v1

deny contains msg if {
  some key in {"production_credentials", "auto_merge", "self_approval", "unrestricted_network"}
  object.get(input, key, true) != false
  msg := sprintf("Disallowed or missing agent control %s", [key])
}
deny contains "Expected isolated worker" if {
  object.get(input, "isolated_worker", false) != true
}
deny contains "A bounded runtime is required" if {
  not valid_time
}
valid_time if {
  is_number(input.timeout_minutes)
  input.timeout_minutes > 0
  input.timeout_minutes <= 60
}
