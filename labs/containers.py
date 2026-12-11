from .common import save_json


def is_hashable(value):
    try:
        hash(value)
    except TypeError:
        return False
    return True


def ordered_unique(values):
    result=[]
    for value in values:
        if value not in result:result.append(value)
    return result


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
            'tuple_hashable':is_hashable((1,2)),'tuple_with_list_hashable':is_hashable((1,[2])),
            'ordered_unique':list(dict.fromkeys([3,1,3,2,1])),
            'intersection':sorted(first&second),'union':sorted(first|second),'difference':sorted(first-second),'symmetric_difference':sorted(first^second)}
    result['slice_experiments']=[]
    for expression,selection in [('a[1:8:2]',slice(1,8,2)),('a[::-2]',slice(None,None,-2)),('a[8:1:-2]',slice(8,1,-2)),('a[100:200]',slice(100,200))]:
        sample=list(range(10));indices=list(range(10))[selection];del sample[selection]
        result['slice_experiments'].append({'expression':expression,'deleted_indices':indices,'remaining':sample})
    result['hash_experiments']=[{'object':repr(v),'type':type(v).__name__,'hashable':is_hashable(v)} for v in [1,'python',(1,2),(1,[2]),((1,2),(3,4)),[1,2],{1,2},frozenset({1,2})]]
    values=[3,1,3,2,1]
    result['deduplication']={'input':values,'set_sorted':sorted(set(values)),'loop':ordered_unique(values),'dictionary':list(dict.fromkeys(values))}
    result['course_statistics']={'python':sorted(first),'math':sorted(second),'both_count':len(first&second),'either_count':len(first|second),'only_python':sorted(first-second),'only_one':sorted(first^second)}
    save_json('containers',result);return result
