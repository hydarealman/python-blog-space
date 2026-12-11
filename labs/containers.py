from .common import save_json


def run():
    a=list(range(10));del a[::2]
    nested=[[1],[2]]; copied=nested.copy();copied[0].append(9)
    bad=[1,2,2,3,2]
    for x in bad:
        if x==2:bad.remove(x)
    values=[1,2,2,3,2]
    first={'202601','202602','202603'};second={'202602','202604'}
    result={'slice_delete':a,'unsafe_delete':bad,'safe_filter':[x for x in values if x!=2],
            'shallow_copy':{'original':nested,'copy':copied,'same_outer':nested is copied,'same_inner':nested[0] is copied[0]},
            'tuple_hashable':True,'tuple_with_list_hashable':False,
            'ordered_unique':list(dict.fromkeys([3,1,3,2,1])),
            'intersection':sorted(first&second),'union':sorted(first|second),'difference':sorted(first-second),'symmetric_difference':sorted(first^second)}
    save_json('containers',result);return result
