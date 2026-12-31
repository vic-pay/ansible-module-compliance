#!/usr/bin/python
# -*- coding: utf-8 -*-

import subprocess
import re
from ansible.module_utils.basic import AnsibleModule

def main():
    module_args = dict(
        exec       = dict(type="str", required=True),
        exit_codes         = dict(type="list", required=False, elements="int", default=[0]),
        exit_negate_check  = dict(type="bool", required=False, default=False),
        stdout_regexp_list = dict(type="list", required=False, elements="str"),
        stdout_regexp_mode = dict(type="str",  required=False, choices=["and", "or"], default="or"),
        stderr_regexp_list = dict(type="list", required=False, elements="str"),
        stderr_regexp_mode = dict(type="str",  required=False, choices=["and", "or"], default="or")
    )

    module = AnsibleModule(
        argument_spec = module_args,
        supports_check_mode = True,
    )

    setting_exec = module.params["exec"]
    setting_exit_codes         = module.params["exit_codes"]
    setting_exit_negate_check  = module.params["exit_negate_check"]
    setting_stdout_regexp_list = module.params["stdout_regexp_list"]
    setting_stdout_regexp_mode = module.params["stdout_regexp_mode"]
    setting_stderr_regexp_list = module.params["stderr_regexp_list"]
    setting_stderr_regexp_mode = module.params["stderr_regexp_mode"]

    result = dict(
        changed = False,
        msg="Ок",
        exec=setting_exec
    )

    if module.check_mode:
        module.exit_json(**result)

    try:
        process = subprocess.run(
            setting_exec,
            shell          = True,
            capture_output = True,
            text           = True
        )
    except Exception as e:
        module.fail_json(msg = "Cant exec %s. Exception: %s" % (setting_exec, e))

    if setting_exit_codes:
        have_match = False
        if process.returncode in setting_exit_codes:
            have_match = True

        if have_match and setting_exit_negate_check:
            module.fail_json(msg = "Exit code %s in %s" % (process.returncode, setting_exit_codes))

        if not have_match and not setting_exit_negate_check:
            module.fail_json(msg = "Exit code %s not in %s" % (process.returncode, setting_exit_codes))

    if setting_stdout_regexp_list:
        have_match = False
        have_mismatch = False
        for r in setting_stdout_regexp_list:
            match = re.search(r, process.stdout)
            if match:
                have_match = True
            else:
                have_mismatch = True

        if setting_stdout_regexp_mode == "or" and not have_match:
            module.fail_json(msg = "Stdout %s does not contain [%s]" % (result.stdout, " or ".join(setting_stdout_regexp_mode)))

        if setting_stdout_regexp_mode == "and" and have_mismatch:
            module.fail_json(msg = "Stdout %s does not contain [%s]" % (result.stdout, " and ".join(setting_stdout_regexp_mode)))

    if setting_stderr_regexp_list:
        have_match = False
        have_mismatch = False
        for r in setting_stderr_regexp_list:
            match = re.search(r, process.stderr)
            if match:
                have_match = True
            else:
                have_mismatch = True

        if setting_stderr_regexp_mode == "or" and not have_match:
            module.fail_json(msg = "Stderr %s does not contain [%s]" % (result.stderr, " or ".join(setting_stderr_regexp_mode)))

        if setting_stderr_regexp_mode == "and" and have_mismatch:
            module.fail_json(msg = "Stderr %s does not contain [%s]" % (result.stderr, " and ".join(setting_stderr_regexp_mode)))

    module.exit_json(**result)


if __name__ == "__main__":
    main()