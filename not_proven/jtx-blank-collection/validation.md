# Validation — NOT PROVEN

- Case: jtx-blank-collection
- Buggy 2.17.03 explore Local->dst (run 51737754388): {"blank_entries": 0, "titled_in_dst": 1} = right
- Buggy 2.17.03 explore Local->src->dst (run 51741932638): {"blank_entries": 0, "titled_in_dst": 1} = right
- Website Nextcloud Tasks (run 51748507074): {"blank_entries": 0, "titled_in_dst": 1} = right
- Conclusion: blank entry left behind is local-only; no blank VTODO syncs to server. Wrong server-data shape does not exist.
- Steps incl DAVx5 login approx 16 claimed, not verified as proven.
