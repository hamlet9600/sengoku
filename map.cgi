#! /usr/local/bin/perl

# ---------------------------------------------------------
#
#              戦国掲示板 v1.31.0000
#
#      (C) Kats Sakuma, 2002-, All Rights Reserved.
#
#	Program name: map.cgi
#	Description:
#		勢力分布図表示のためのプログラム
#
# ---------------------------------------------------------
#	Update Date		App Version		Description
#	-- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- --
#	2002/05/06		1.00.0000		新規作成
#	2002/07/06		1.00.2000		オリジナル画像が表示されない
#									バグの修正
#
# ---------------------------------------------------------

# --- --- --- Perl バージョン要求
require 5.004;

# --- --- --- ライブラリパス
use lib 'lib';

# --- --- --- インクルード

require 'filerw.pl';

# --- --- --- メインルーチン

# 全大名レコードの取得
@lords = &QueryRecord('dat/chr.cgi','2','6');

# イメージID配列、武将名配列の作成
# 配列初期化
@img = ('') x 19;
@name = ('') x 19;
# 全大名ループ
foreach $lord (@lords){
	# データ配列化
	@dat = split("\t",$lord);
	# 領国配列化
	@lands = split(",", $dat[11]);

	# 全領国ループ
	foreach $land (@lands){
		if($dat[6] =~ /^http/){
			$img[$land - 1] = $dat[6];
		}else{
			$img[$land - 1] = sprintf("images\/prt_%02d\.gif", $dat[6]);
		}
		$name[$land - 1] = $dat[4] . $dat[5];
	}
}

# HTML出力
# 表示 01 --- --- ---
print <<"__HTML01__";
Content-Type: text/html

<!DOCTYPE HTML PUBLIC "-//W3C//DTD HTML 4.01 Transitional//EN">
<html>
<head>
<META http-equiv="Content-Type" content="text/html; charset=Shift_JIS">
<META http-equiv="Content-Script-Type" content="JavaScript1.1">
<META http-equiv="Content-Style-Type" content="text/css">
<script language="JavaScript">
<!--
if(navigator.appName == 'Netscape' ){
	document.write('<link rel="STYLESHEET" href="sengoku_ns.css">');
}else{
	document.write('<link rel="STYLESHEET" href="sengoku.css">');
}
//-->
</script>
<title>戦国掲示板【勢力分布図】</title>
</head>
<body>
<div style="position: absolute; left: 0px; top: 0px; width: 570px; height: 415px"> 
	<img src="images/map.gif" width="724" height="525"> 
</div>

<div style="position: absolute; left: 494px; top: 98px; width: 100px; height: 80px"> 
	<img src="$img[0]" width="65" height="65" class="trp"><br>
	<em>$name[0]</em>
</div>
<div style="position: absolute; left: 374px; top: 186px; width: 100px; height: 80px"> 
	<img src="$img[1]" width="65" height="65" class="trp"><br>
	<em>$name[1]</em>
</div>
<div style="position: absolute; left: 278px; top: 256px; width: 100px; height: 80px"> 
	<img src="$img[2]" width="65" height="65" class="trp"><br>
	<em>$name[2]</em>
</div>
<div style="position: absolute; left: 462px; top: 334px; width: 100px; height: 80px"> 
	<img src="$img[3]" width="65" height="65" class="trp"><br>
	<em>$name[3]</em>
</div>
<div style="position: absolute; left: 420px; top: 440px; width: 100px; height: 80px"> 
	<img src="$img[4]" width="65" height="65" class="trp"><br>
	<em>$name[4]</em>
</div>
<div style="position: absolute; left: 348px; top: 336px; width: 100px; height: 80px"> 
	<img src="$img[5]" width="65" height="65" class="trp"><br>
	<em>$name[5]</em>
</div>
<div style="position: absolute; left: 332px; top: 498px; width: 100px; height: 80px"> 
	<img src="$img[6]" width="65" height="65" class="trp"><br>
	<em>$name[6]</em>
</div>
<div style="position: absolute; left: 288px; top: 416px; width: 100px; height: 80px"> 
	<img src="$img[7]" width="65" height="65" class="trp"><br>
	<em>$name[7]</em>
</div>
<div style="position: absolute; left: 210px; top: 416px; width: 100px; height: 80px"> 
	<img src="$img[8]" width="65" height="65" class="trp"><br>
	<em>$name[8]</em>
</div>
<div style="position: absolute; left: 134px; top: 386px; width: 100px; height: 80px"> 
	<img src="$img[9]" width="65" height="65" class="trp"><br>
	<em>$name[9]</em>
</div>
<div style="position: absolute; left: 108px; top: 306px; width: 100px; height: 80px"> 
	<img src="$img[10]" width="65" height="65" class="trp"><br>
	<em>$name[10]</em>
</div>
<div style="position: absolute; left: 172px; top: 250px; width: 100px; height: 80px"> 
	<img src="$img[11]" width="65" height="65" class="trp"><br>
	<em>$name[11]</em>
</div>
<div style="position: absolute; left: 236px; top: 174px; width: 100px; height: 80px"> 
	<img src="$img[12]" width="65" height="65" class="trp"><br>
	<em>$name[12]</em>
</div>
<div style="position: absolute; left: 300px; top: 100px; width: 100px; height: 80px"> 
	<img src="$img[13]" width="65" height="65" class="trp"><br>
	<em>$name[13]</em>
</div>
<div style="position: absolute; left: 246px; top: 20px; width: 100px; height: 80px"> 
	<img src="$img[14]" width="65" height="65" class="trp"><br>
	<em>$name[14]</em>
</div>
<div style="position: absolute; left: 164px; top: 72px; width: 100px; height: 80px"> 
	<img src="$img[15]" width="65" height="65" class="trp"><br>
	<em>$name[15]</em>
</div>
<div style="position: absolute; left: 84px; top: 122px; width: 100px; height: 80px"> 
	<img src="$img[16]" width="65" height="65" class="trp"><br>
	<em>$name[16]</em>
</div>
<div style="position: absolute; left: 8px; top: 156px; width: 100px; height: 80px"> 
	<img src="$img[17]" width="65" height="65" class="trp"><br>
	<em>$name[17]</em>
</div>
<div style="position: absolute; left: 10px; top: 260px; width: 100px; height: 80px"> 
	<img src="$img[18]" width="65" height="65" class="trp"><br>
	<em>$name[18]</em>
</div>
</body>
</html>
__HTML01__
# --- --- --- 表示 01 ここまで

exit;

