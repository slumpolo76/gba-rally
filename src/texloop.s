@ void tex_pairs(u16*dst,int n,u32 U,u32 dU,u32 v,u32 dv,const u8*tex)
@ U ha la parte intera (0..31) nei 5 bit alti; v e' in 16.16. n = coppie di pixel (>0)
    .section .iwram.texloop,"ax",%progbits
    .arm
    .global tex_pairs
    .type tex_pairs,%function
tex_pairs:
    push {r4-r9,lr}
    ldr r4,[sp,#28]
    ldr r5,[sp,#32]
    ldr r6,[sp,#36]
    mov r7,#0xfc0
1:  and r8,r7,r4,lsr #10
    orr r8,r8,r2,lsr #26
    ldrb r8,[r6,r8]
    add r4,r4,r5
    add r2,r2,r3
    and r9,r7,r4,lsr #10
    orr r9,r9,r2,lsr #26
    ldrb r9,[r6,r9]
    add r4,r4,r5
    add r2,r2,r3
    orr r8,r8,r9,lsl #8
    strh r8,[r0],#2
    subs r1,r1,#1
    bne 1b
    pop {r4-r9,lr}
    bx lr
