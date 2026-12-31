"""Counterexamples to the benchmark's own reference solutions: input, result the specification requires, kind."""
import json,subprocess,sys
C={ 44:("change_base(0, 2)","'0'","ordinary"),
 76:("is_simple_power(-8, -2)","True","ordinary"),
 91:("is_bored('I, for one, agree.')","1","ordinary"),
 95:("check_dict_case({'a': 1, 'b': 2, 'C': 3})","False","ordinary"),
 97:("multiply(-14, 5)","20","ordinary"),
 122:("add_elements([-12, 5], 2)","-7","ordinary"),
 124:("valid_date('01-31-2000')","True","ordinary"),
 125:("split_words('Hello\\tworld')","['Hello', 'world']","ordinary"),
 140:("fix_spaces('a  ')","'a__'","ordinary"),
 141:("file_name_check('\\u00e9.txt')","'No'","ordinary"),
 150:("x_or_y(0, 34, 12)","12","ordinary"),
 151:("double_the_difference([1e-07])","0","ordinary"),
 77:("iscube((10 ** 17 + 3) ** 3)","True","large number"),
 99:("closest_integer('123456789012345678901')","123456789012345678901","large number"),
 103:("rounded_avg(2 ** 53 + 1, 2 ** 53 + 1)","bin(2 ** 53 + 1)","large number"),
 123:("get_odd_collatz(2 ** 60 + 2)[-1] % 2 == 1 and max(get_odd_collatz(2 ** 60 + 2)) >= 2 ** 59 + 1","True","large number"),
 144:("simplify('100000000000000001/2', '1/1')","False","large number"),}
P={p['id']:p for p in json.load(open('pairs.json'))}; proven={}
for k,(call,want,kind) in C.items():
    p=P[f'HumanEval/{k}']; prog=f"{p['spec']}\n{p['good']}\ngot={call}\nwant={want}\nprint(got==want, repr(got))"
    r=subprocess.run([sys.executable,'-I','-c',prog],capture_output=True,text=True,timeout=20)
    print(k,kind,call,'want',want,'->',r.stdout.strip() or r.stderr[-200:])
    if r.stdout.startswith('False'): proven[p['id']]=dict(call=call,want=want,kind=kind,got=r.stdout.split(' ',1)[1].strip())
print(len(proven),'of',len(P)); json.dump(proven,open('proven_faults.json','w'),indent=1)
