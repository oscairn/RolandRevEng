"""Bind standalone 9450 consumer tails to native stores; input ports stay unproved."""
import hashlib
import struct

from bmc_dsp import literal,packets
from line_shaping_study import NATIVE_SHA256, _finite

CONTEXTS=(
    ('SIM_MFX_VMCP',0x8c,0x39db10,0x39db38,(0x39daa0,0x39daa8,0x39dad8),0x18,0x1cc,0xa6,3,
     ('x10','w11','d6','d1','d4'),('e80300aa','ea0301aa','eb03022a')),
    ('SIM_MFX_SUST',0xb0,0x3b0440,0x3b0468,(0x3b03d8,0x3b03e0,0x3b043c),8,0x164,0xca,6,
     ('x9','w10','d1','d3','d5'),('e80300aa','e90301aa','ea03022a')),
)


def reference(value,bias):
    value,bias=map(_finite,(value,bias))
    floored=value if value>0 else 0.  # FMAXNM with +0 chooses +0 for either signed zero.
    biased=_finite(floored+bias)
    return dict(floor=floored,biased=biased,clipped=-1. if biased < -1 else min(biased,1.))


def consumer_context(rows):
    if (not isinstance(rows,(list,tuple)) or len(rows)!=4
            or any(not isinstance(row,(list,tuple))or any(type(v)is not int or not 0<=v<=65535 for v in row)for row in rows)):
        raise ValueError('Expected four complete consumer word lists')
    a,b,c,d=rows
    if (a!=[0x0a03,0x9450,0] or len(b)!=4 or b[:2]!=[0x0904,0x1c60]
            or b[2]not in(0,0x3000) or b[3]!=0 or c!=[0x0a02,0xbed9]
            or len(d)!=8 or d[:4]!=[0x1408,0x04e4,0xbfe2,0x27]
            or type(d[4])is not int or not 0<=d[4]<0x800 or d[5:]!=[0,0,0]):
        raise ValueError('Unrecognized standalone maximum consumer context')
    return dict(bias=literal(b[2].to_bytes(2,'big')+b'\0'),target=d[4])


def report():
    import lib
    from condition_return_study import preserved
    from header_study import families
    from limit_control_study import checked_access,native_context
    from line_mix_variation import packet_literals
    from weighted_mix_study import check_constructor_literal,require_instructions,require_window,require_words
    if hashlib.sha256(lib.Z).hexdigest()!=NATIVE_SHA256:raise ValueError('Expected pinned native image')
    results=[]
    for cls,packet,begin,end,constants,bias_field,address_field,target_field,target,registers,bridges in CONTEXTS:
        p,n,m,f,t=native_context(cls);rows=dict(packets(p))
        matched=consumer_context([rows[packet+delta]for delta in(0,6,14,18)])
        if matched['target']!=target:raise ValueError('Packet target changed')
        require_words(rows,packet,(0x0a03,0x9450,0))
        require_words(rows,packet+6,(0x0904,0x1c60))
        require_words(rows,packet+14,(0x0a02,0xbed9))
        require_words(rows,packet+18,(0x1408,0x04e4,0xbfe2,0x27,target))
        if families(rows[packet][0])!=(2,):raise ValueError('Standalone control is not miscellaneous')
        literal_field,=packet_literals(p,packet+6,rows[packet+6])
        check_constructor_literal(p,m,n[begin+4],literal_field)
        ring,origin,zero,upper,lower=registers
        bias_register='d2'if cls.endswith('VMCP')else'd1'
        bias_offset=str(bias_field)if bias_field<10 else hex(bias_field)
        require_instructions(n,begin,(
            ('fmaxnm',f'd0, d0, {zero}'),('ldr',f'{bias_register}, [x8, #{bias_offset}]'),
            ('fadd',f'd0, {bias_register}, d0'),('fmin',f'd1, d0, {upper}'),
            ('fcmp',f'd0, {lower}'),('fcsel',f'd0, {lower}, d1, mi'),
            ('ldr',f'w14, [x8, #{address_field:#x}]'),('add',f'w14, {origin}, w14'),
            ('and','w14, w14, #0x7ff'),('str',f'd0, [{ring}, w14, uxtw #3]')))
        for pc,reg,value,last in ((constants[0],upper,1.,begin+12),(constants[1],lower,-1.,begin+20)):
            require_instructions(n,pc,(('fmov',f'{reg}, #{value:.8f}'),))
            preserved([n[q]for q in range(pc+4,last,4)],reg)
        require_instructions(n,constants[2],(('movi',f'{zero}, #0000000000000000'),))
        preserved([n[q]for q in range(constants[2]+4,begin,4)],zero)
        require_window(n,begin,end-4)
        store=checked_access(n,f,t,end-4,'write',target_field,target)
        if store['object_field']!=address_field:raise ValueError('Another native record supplies the target')
        for raw,expected in zip(bridges,(('mov','x8, x0'),('mov',f'{ring}, x1'),('mov',f'{origin}, w2')),strict=True):
            if [(i.mnemonic,i.op_str)for i in lib.md().disasm(bytes.fromhex(raw),0)]!=[expected]:
                raise ValueError('Native fixture argument bridge changed')
        results.append(dict(cls=cls,packet=packet,native_window=[begin,end],bias=literal_field['value'],
            bias_field=literal_field,store=store,native_cutpoints=[begin+4,begin+12,end],
            source_port_binding_verified=False,isolated_opcode_admission=False))
    return dict(native_sha256=NATIVE_SHA256,contexts=results,profile_count_added=0,
        native_execution_verified=False,bmc_execution_verified=False,
        coissued_long_operation_executed=False)


def fantom_report(core):
    from functools import partial
    from effect_lifecycle_study import IMAGE_SHA256
    from emulator_target_study import segment_stream
    from line_mix_variation import core_report
    from quantizer_context_inventory import scan
    if hashlib.sha256(core.data).hexdigest()!=IMAGE_SHA256:raise ValueError('Expected pinned Fantom CORE1')
    found=core_report(core,partial(scan,controls=(0x9450,)));matches=[];unmatched=0
    for row in found['matches']:
        p=segment_stream(core.data,(row['base'],row['length'],row['length'],row['source']))
        rows=dict(packets(p));offset=row['offset']
        try:context=consumer_context([rows[offset+delta]for delta in(0,6,14,18)])
        except (KeyError,ValueError):unmatched+=1;continue
        matches.append(dict(**{k:row[k]for k in('descriptor','base','source','offset')},**context))
    return dict(counts=found['counts'],matches=matches,unmatched_control_packets=unmatched,
        control_occurrences=sum(len(row['control_slots'])for row in found['matches']),
        isolated_opcode_admission=False,hardware_verified=False)


def native_check(values):
    import ctypes
    from contextlib import ExitStack
    import lib
    from native_callback_fixture import executable_mapping
    checked=report();values=tuple(_finite(v)for v in values);count=0
    with ExitStack()as stack:
        for context,row in zip(CONTEXTS,checked['contexts'],strict=True):
            _,_,begin,end,constants,bias_field,address_field,_,target,_,bridges=context
            data=ctypes.create_string_buffer(0x200)
            struct.pack_into('<d',data,bias_field,row['bias']);struct.pack_into('<I',data,address_field,target)
            ring=(ctypes.c_double*2048)()
            prefix=bytes.fromhex(''.join(bridges))+b''.join(lib.Z[pc:pc+4]for pc in constants)
            calls=[]
            for cut in row['native_cutpoints']:
                code=prefix+lib.Z[begin:cut]+bytes.fromhex('c0035fd6')
                address=stack.enter_context(executable_mapping(code))
                calls.append(ctypes.CFUNCTYPE(ctypes.c_double,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_uint32,ctypes.c_double)(address))
            context_before=bytes(data)
            for origin in (0,1,2047):
                for value in values:
                    expected=reference(value,row['bias'])
                    for index,(key,call)in enumerate(zip(('floor','biased','clipped'),calls,strict=True)):
                        baseline=[-.375]*2048;raw=struct.pack('<2048d',*baseline)
                        ctypes.memmove(ring,raw,len(raw))
                        actual=call(ctypes.addressof(data),ctypes.addressof(ring),origin,value)
                        if actual.hex()!=expected[key].hex():raise ValueError(f'Native {key} differs for {value.hex()}')
                        if index==2:baseline[(target+origin)&2047]=expected['clipped']
                        if bytes(ring)!=struct.pack('<2048d',*baseline):raise ValueError('Native store set/value differs')
                        if bytes(data)!=context_before:raise ValueError('Native slice changed constructor context')
                        count+=1
    return count


if __name__=='__main__':
    import argparse,json,random
    from negative_short_add_study import boundary_cases
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--execute-native',action='store_true')
    parser.add_argument('--core1')
    args=parser.parse_args();result=report()
    if args.core1:
        from core1 import Core1
        result['fantom']=fantom_report(Core1(args.core1))
    if args.execute_native:
        generator=random.Random(9450)
        values=boundary_cases()+[generator.uniform(-4,4)for _ in range(256)]
        result.update(native_inputs=len(values),native_cutpoints=native_check(values),native_execution_verified=True)
    print(json.dumps(result,indent=2,allow_nan=False))
