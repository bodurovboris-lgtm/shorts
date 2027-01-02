// Runs the engine on ARM machines: the few AVX calls it uses, as pairs of NEON registers.
#pragma once
#include <arm_neon.h>
struct __m256{float32x4_t a,b;};struct __m256i{int32x4_t a,b;};
enum{_CMP_GE_OQ,_CMP_LE_OQ,_CMP_GT_OQ,_CMP_LT_OQ};
#define FI static inline __attribute__((always_inline))
FI __m256 _mm256_set1_ps(float x){float32x4_t v=vdupq_n_f32(x);return{v,v};}
FI __m256 _mm256_setzero_ps(){return _mm256_set1_ps(0);}
FI __m256 _mm256_load_ps(const float*p){return{vld1q_f32(p),vld1q_f32(p+4)};}
FI void _mm256_store_ps(float*p,__m256 v){vst1q_f32(p,v.a);vst1q_f32(p+4,v.b);}
#define B_(n,f) FI __m256 n(__m256 x,__m256 y){return{f(x.a,y.a),f(x.b,y.b)};}
B_(_mm256_add_ps,vaddq_f32)B_(_mm256_sub_ps,vsubq_f32)B_(_mm256_mul_ps,vmulq_f32)B_(_mm256_div_ps,vdivq_f32)
// x86 min/max return the second operand on NaN
FI float32x4_t mx_(float32x4_t a,float32x4_t b){return vbslq_f32(vcgtq_f32(a,b),a,b);}
FI float32x4_t mn_(float32x4_t a,float32x4_t b){return vbslq_f32(vcltq_f32(a,b),a,b);}
B_(_mm256_max_ps,mx_)B_(_mm256_min_ps,mn_)
#define R_F vreinterpretq_f32_u32
#define R_U vreinterpretq_u32_f32
FI __m256 _mm256_and_ps(__m256 x,__m256 y){return{R_F(vandq_u32(R_U(x.a),R_U(y.a))),R_F(vandq_u32(R_U(x.b),R_U(y.b)))};}
template<int K>FI float32x4_t cm_(float32x4_t a,float32x4_t b){return R_F(K==_CMP_GE_OQ?vcgeq_f32(a,b):K==_CMP_LE_OQ?vcleq_f32(a,b):K==_CMP_GT_OQ?vcgtq_f32(a,b):vcltq_f32(a,b));}
#define _mm256_cmp_ps(x,y,k) ([&]()__attribute__((always_inline)){__m256 X_=(x),Y_=(y);return __m256{cm_<k>(X_.a,Y_.a),cm_<k>(X_.b,Y_.b)};}())
FI __m256i _mm256_set1_epi32(int x){int32x4_t v=vdupq_n_s32(x);return{v,v};}
FI __m256i _mm256_load_si256(const __m256i*p){const int*q=(const int*)p;return{vld1q_s32(q),vld1q_s32(q+4)};}
FI __m256i _mm256_cmpgt_epi32(__m256i x,__m256i y){return{vreinterpretq_s32_u32(vcgtq_s32(x.a,y.a)),vreinterpretq_s32_u32(vcgtq_s32(x.b,y.b))};}
FI __m256 _mm256_castsi256_ps(__m256i x){return{vreinterpretq_f32_s32(x.a),vreinterpretq_f32_s32(x.b)};}
FI int _mm256_movemask_ps(__m256 x){static const uint32_t w_[4]={1,2,4,8};uint32x4_t w=vld1q_u32(w_);auto f=[&](float32x4_t v){return(int)vaddvq_u32(vandq_u32(vshrq_n_u32(R_U(v),31)*vdupq_n_u32(15),w));};return f(x.a)|f(x.b)<<4;}
#undef B_
#undef FI
#undef R_F
#undef R_U
