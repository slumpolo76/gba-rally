    .section .rodata
    .global pcm_music
    .global pcm_music_end
    .balign 4
pcm_music:
    .incbin "data/music.pcm"
pcm_music_end:
    .global pcm_engine
    .global pcm_engine_end
    .balign 4
pcm_engine:
    .incbin "data/engine.pcm"
pcm_engine_end:
    .global pcm_skid
    .global pcm_skid_end
    .balign 4
pcm_skid:
    .incbin "data/skid.pcm"
pcm_skid_end:
    .global pcm_move
    .global pcm_move_end
    .balign 4
pcm_move:
    .incbin "data/move.pcm"
pcm_move_end:
    .global pcm_select
    .global pcm_select_end
    .balign 4
pcm_select:
    .incbin "data/select.pcm"
pcm_select_end:
    .global pcm_back
    .global pcm_back_end
    .balign 4
pcm_back:
    .incbin "data/back.pcm"
pcm_back_end:
    .global pcm_beep
    .global pcm_beep_end
    .balign 4
pcm_beep:
    .incbin "data/beep.pcm"
pcm_beep_end:
    .global pcm_go
    .global pcm_go_end
    .balign 4
pcm_go:
    .incbin "data/go.pcm"
pcm_go_end:
    .global pcm_lap
    .global pcm_lap_end
    .balign 4
pcm_lap:
    .incbin "data/lap.pcm"
pcm_lap_end:
    .global pcm_finish
    .global pcm_finish_end
    .balign 4
pcm_finish:
    .incbin "data/finish.pcm"
pcm_finish_end:
    .global pcm_turbo
    .global pcm_turbo_end
    .balign 4
pcm_turbo:
    .incbin "data/turbo.pcm"
pcm_turbo_end:
    .global pcm_crash
    .global pcm_crash_end
    .balign 4
pcm_crash:
    .incbin "data/crash.pcm"
pcm_crash_end:
    .global pcm_ann_3
    .global pcm_ann_3_end
    .balign 4
pcm_ann_3:
    .incbin "data/ann_3.pcm"
pcm_ann_3_end:
    .global pcm_ann_2
    .global pcm_ann_2_end
    .balign 4
pcm_ann_2:
    .incbin "data/ann_2.pcm"
pcm_ann_2_end:
    .global pcm_ann_1
    .global pcm_ann_1_end
    .balign 4
pcm_ann_1:
    .incbin "data/ann_1.pcm"
pcm_ann_1_end:
    .global pcm_ann_go
    .global pcm_ann_go_end
    .balign 4
pcm_ann_go:
    .incbin "data/ann_go.pcm"
pcm_ann_go_end:
    .global pcm_ann_checkpoint
    .global pcm_ann_checkpoint_end
    .balign 4
pcm_ann_checkpoint:
    .incbin "data/ann_checkpoint.pcm"
pcm_ann_checkpoint_end:
    .global pcm_ann_final_lap
    .global pcm_ann_final_lap_end
    .balign 4
pcm_ann_final_lap:
    .incbin "data/ann_final_lap.pcm"
pcm_ann_final_lap_end:
    .global pcm_ann_finish
    .global pcm_ann_finish_end
    .balign 4
pcm_ann_finish:
    .incbin "data/ann_finish.pcm"
pcm_ann_finish_end:
    .global pcm_ann_gameover
    .global pcm_ann_gameover_end
    .balign 4
pcm_ann_gameover:
    .incbin "data/ann_gameover.pcm"
pcm_ann_gameover_end:
    .global pcm_nav_long_easy_right
    .global pcm_nav_long_easy_right_end
    .balign 4
pcm_nav_long_easy_right:
    .incbin "data/nav_long_easy_right.pcm"
pcm_nav_long_easy_right_end:
    .global pcm_nav_easy_left
    .global pcm_nav_easy_left_end
    .balign 4
pcm_nav_easy_left:
    .incbin "data/nav_easy_left.pcm"
pcm_nav_easy_left_end:
    .global pcm_nav_medium_right
    .global pcm_nav_medium_right_end
    .balign 4
pcm_nav_medium_right:
    .incbin "data/nav_medium_right.pcm"
pcm_nav_medium_right_end:
    .global pcm_nav_caution_water
    .global pcm_nav_caution_water_end
    .balign 4
pcm_nav_caution_water:
    .incbin "data/nav_caution_water.pcm"
pcm_nav_caution_water_end:
    .global pcm_nav_hairpin_right
    .global pcm_nav_hairpin_right_end
    .balign 4
pcm_nav_hairpin_right:
    .incbin "data/nav_hairpin_right.pcm"
pcm_nav_hairpin_right_end:
    .global pcm_nav_easy_right
    .global pcm_nav_easy_right_end
    .balign 4
pcm_nav_easy_right:
    .incbin "data/nav_easy_right.pcm"
pcm_nav_easy_right_end:
    .global pcm_nav_medium_left
    .global pcm_nav_medium_left_end
    .balign 4
pcm_nav_medium_left:
    .incbin "data/nav_medium_left.pcm"
pcm_nav_medium_left_end:
    .global pcm_nav_over_jump
    .global pcm_nav_over_jump_end
    .balign 4
pcm_nav_over_jump:
    .incbin "data/nav_over_jump.pcm"
pcm_nav_over_jump_end:
    .global pcm_nav_long_medium_right
    .global pcm_nav_long_medium_right_end
    .balign 4
pcm_nav_long_medium_right:
    .incbin "data/nav_long_medium_right.pcm"
pcm_nav_long_medium_right_end:
    .global pcm_nav_caution_hard_left
    .global pcm_nav_caution_hard_left_end
    .balign 4
pcm_nav_caution_hard_left:
    .incbin "data/nav_caution_hard_left.pcm"
pcm_nav_caution_hard_left_end:
    .global pcm_nav_easy_right_finish
    .global pcm_nav_easy_right_finish_end
    .balign 4
pcm_nav_easy_right_finish:
    .incbin "data/nav_easy_right_finish.pcm"
pcm_nav_easy_right_finish_end:
    .global pcm_nav_caution_tunnel
    .global pcm_nav_caution_tunnel_end
    .balign 4
pcm_nav_caution_tunnel:
    .incbin "data/nav_caution_tunnel.pcm"
pcm_nav_caution_tunnel_end:
    .global pcm_nav_medium_right_tightens
    .global pcm_nav_medium_right_tightens_end
    .balign 4
pcm_nav_medium_right_tightens:
    .incbin "data/nav_medium_right_tightens.pcm"
pcm_nav_medium_right_tightens_end:
    .global pcm_nav_over_bridge
    .global pcm_nav_over_bridge_end
    .balign 4
pcm_nav_over_bridge:
    .incbin "data/nav_over_bridge.pcm"
pcm_nav_over_bridge_end:
    .global pcm_nav_hairpin_left
    .global pcm_nav_hairpin_left_end
    .balign 4
pcm_nav_hairpin_left:
    .incbin "data/nav_hairpin_left.pcm"
pcm_nav_hairpin_left_end:
    .global pcm_nav_hard_hairpin_right
    .global pcm_nav_hard_hairpin_right_end
    .balign 4
pcm_nav_hard_hairpin_right:
    .incbin "data/nav_hard_hairpin_right.pcm"
pcm_nav_hard_hairpin_right_end:
    .global pcm_nav_tunnel_easy_left
    .global pcm_nav_tunnel_easy_left_end
    .balign 4
pcm_nav_tunnel_easy_left:
    .incbin "data/nav_tunnel_easy_left.pcm"
pcm_nav_tunnel_easy_left_end:
    .global pcm_nav_hard_right
    .global pcm_nav_hard_right_end
    .balign 4
pcm_nav_hard_right:
    .incbin "data/nav_hard_right.pcm"
pcm_nav_hard_right_end:
    .global pcm_nav_flat_out
    .global pcm_nav_flat_out_end
    .balign 4
pcm_nav_flat_out:
    .incbin "data/nav_flat_out.pcm"
pcm_nav_flat_out_end:
    .global pcm_nav_easy_right_flat_out
    .global pcm_nav_easy_right_flat_out_end
    .balign 4
pcm_nav_easy_right_flat_out:
    .incbin "data/nav_easy_right_flat_out.pcm"
pcm_nav_easy_right_flat_out_end:
    .global pcm_nav_water_medium_left
    .global pcm_nav_water_medium_left_end
    .balign 4
pcm_nav_water_medium_left:
    .incbin "data/nav_water_medium_left.pcm"
pcm_nav_water_medium_left_end:
    .global pcm_nav_hard_right_maybe
    .global pcm_nav_hard_right_maybe_end
    .balign 4
pcm_nav_hard_right_maybe:
    .incbin "data/nav_hard_right_maybe.pcm"
pcm_nav_hard_right_maybe_end:
    .space 1216
