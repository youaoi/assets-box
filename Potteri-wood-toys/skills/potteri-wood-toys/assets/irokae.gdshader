shader_type spatial;
// base.rgb = 色のない木目と陰影（明るさの倍率 / 1.5）。sRGB の値のまま掛け算するので source_color を付けない
uniform sampler2D base : filter_linear_mipmap;
uniform sampler2D mask : filter_linear_mipmap;  // R=メイン G=サブ B=木地、黒=固定
uniform vec3 col_main;
uniform vec3 col_sub;
uniform vec3 col_wood = vec3(0.957, 0.812, 0.639);
uniform vec3 under = vec3(0.957, 0.812, 0.639);  // 透けて見える木の色
uniform vec3 col_fixed;                          // 目・鼻など、替えない色
uniform float cover = 1.0;                       // 塗りの濃さ 0〜1
void fragment() {
	vec3 m = texture(mask, UV).rgb;
	vec3 c = m.r * mix(under, col_main, cover) + m.g * mix(under, col_sub, cover) + m.b * col_wood + max(0.0, 1.0 - m.r - m.g - m.b) * col_fixed;
	vec3 s = clamp(texture(base, UV).rgb * 1.5 * c, 0.0, 1.0);
	ALBEDO = mix(pow((s + 0.055) / 1.055, vec3(2.4)), s / 12.92, lessThan(s, vec3(0.04045))) * 0.8;
	ROUGHNESS = 0.62;
}
