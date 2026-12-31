#!/usr/bin/python
# -*- coding: utf-8 -*-

import os
import pwd
import grp
import re
from ansible.module_utils.basic import AnsibleModule

def main():
    module_args = dict(
        path   = dict(type="path", required=True),
        exists = dict(type="bool", required=False, default=True),
        owner  = dict(type="str",  required=False),
        group  = dict(type="str",  required=False),
        modes       = dict(type="list", required=False, elements="str"),
        regexp_list = dict(type="list", required=False, elements="str"),
        regexp_mode = dict(type="str",  required=False, choices=["and", "or"], default="or")
    )

    module = AnsibleModule(
        argument_spec = module_args,
        supports_check_mode = True,
    )

    setting_path   = module.params["path"]
    setting_exists = module.params["exists"]
    setting_owner  = module.params["owner"]
    setting_group  = module.params["group"]
    setting_modes  = module.params["modes"]
    setting_regexp_list = module.params["regexp_list"]
    setting_regexp_mode = module.params["regexp_mode"]

    if setting_owner == None and setting_group == None and setting_modes == None and setting_regexp_list == None:
        module.fail_json(msg = "No owner or group or modes or regexps defined")

    result = dict(
        changed = False,
        msg="Ок",
        path=setting_path
    )

    if module.check_mode:
        module.exit_json(**result)

    if not os.path.exists(setting_path):
        if setting_exists:
            module.fail_json(msg = "Path %s does not exists" % (setting_path))
        else:
            module.exit_json(**result)

    stats = os.stat(setting_path)
    
    if setting_modes:
        mode = oct(stats.st_mode)[-3:]
        if mode not in setting_modes:
            module.fail_json(msg = "Path %s with mode %s not in %s" % (setting_path, mode, setting_modes))

    if setting_owner:
        uid   = stats.st_uid
        owner = pwd.getpwuid(uid).pw_name
        if setting_owner != uid and setting_owner != owner:
            module.fail_json(msg = "Path %s with owner %s (%s) not %s" % (setting_path, owner, uid, setting_owner))

    if setting_group:
        gid   = stats.st_gid
        group = grp.getgrgid(gid).gr_name
        if setting_group != gid and setting_group != group:
            module.fail_json(msg = "Path %s with group %s (%s) not %s" % (setting_path, group, gid, setting_group))

    if setting_regexp_list:
        try:
            with open(setting_path, mode="r", encoding="utf-8", errors="replace") as f:
                text = f.read()
        except Exception as e:
            module.fail_json(msg = "Cant read %s. Exception: %s" % (setting_path, e))

        have_match = False
        have_mismatch = False
        for r in setting_regexp_list:
            match = re.search(r, text)
            if match:
                have_match = True
            else:
                have_mismatch = True

        if setting_regexp_mode == "or" and not have_match:
            module.fail_json(msg = "Path %s does not contain [%s]" % (setting_path, " or ".join(setting_regexp_list)))

        if setting_regexp_mode == "and" and have_mismatch:
            module.fail_json(msg = "Path %s does not contain [%s]" % (setting_path, " and ".join(setting_regexp_list)))

    module.exit_json(**result)


if __name__ == "__main__":
    main()

