#! /usr/local/bin/perl

# ---------------------------------------------------------
#
#              戦国掲示板 v1.31.0000
#
#      (C) Kats Sakuma, 2002-, All Rights Reserved.
#
#	Program name: showconf.cgi
#	Description:
#		固有設定表示のためのプログラム
#
# ---------------------------------------------------------
#	Update Date		App Version		Description
#	-- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- --
#	2002/05/24		1.00.0000		新規作成
#	2002/09/08		1.00.3000		Content-Typeヘッダが
#									なかった不具合を修正
#	2003/02/25		1.30.0000		ソート方法の設定を追加
#
# ---------------------------------------------------------

# --- --- --- Perl バージョン要求
require 5.004;

# --- --- --- ライブラリパス
use lib 'lib';

# --- --- --- インクルード

require 'setting.pl';

# --- --- --- メインルーチン

# 内容編集
$dblchk = ($S_dblcheck == 1)?'あり':'なし';
$pstlck = ($S_postlock == 0)?'制限なし':$S_postlock . '分間';
$btpres = ($S_byteperres == 0)?'制限なし':'半角換算' . $S_byteperres . '文字';
$newmrk = ($S_newspan == 0)?'表示なし':'投稿から' . $S_newspan . '日間';
$sortm = ($S_sorttype == 0)?'返信の新しい順':'親投稿の新しい順';

# HTML表示
# 表示 01 --- --- ---
print <<"__HTML01__";
Content-Type: text/html;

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
<title>戦国掲示板【固有設定一覧】</title>
</head>
<body>

<div align="center">
<h4>固有設定一覧</h4>
<table width="600" border="0" cellspacing="0" cellpadding="15" >
	<tr>
		<td width="600" bgcolor="#FFFFFF">
			<p>ここに設置されている戦国掲示板の固有の設定は以下のとおりです。</p>
			<table width="350" border="0" cellspacing="0" cellpadding="5" class="form">
				<tr>
					<td bgcolor="#FFCCCC" width="200">クッキーの有効日数</td>
					<td width="150">$S_ckmax日</td>
				</tr>
				<tr>
					<td bgcolor="#FFCCCC">投稿の保存数</td>
					<td>$S_maxres件</td>
				</tr>
				<tr>
					<td bgcolor="#FFCCCC">1ページあたりの投稿数</td>
					<td>$S_resperpage件</td>
				</tr>
				<tr>
					<td bgcolor="#FFCCCC">戦略進行の発生時刻</td>
					<td>毎日$S_prghour時00分</td>
				</tr>
				<tr>
					<td bgcolor="#FFCCCC">二重投稿チェック</td>
					<td>$dblchk</td>
				</tr>
				<tr>
					<td bgcolor="#FFCCCC">連続投稿制限時間</td>
					<td>$pstlck</td>
				</tr>
				<tr>
					<td bgcolor="#FFCCCC">1投稿あたりの文字数制限</td>
					<td>$btpres</td>
				</tr>
				<tr>
					<td bgcolor="#FFCCCC">Newマーク表\示期間</td>
					<td>$newmrk</td>
				</tr>
				<tr>
					<td bgcolor="#FFCCCC">投稿ソ\ート方式</td>
					<td>$sortm</td>
				</tr>
			</table>
			<p align="center"><a href="howto.html"><img src="images/back.gif" alt="戻る" border="0"></a></p>
		</td>
	</tr>
</table>
</div>

<hr>
<address><p>戦国掲示板 Feudal BBS ver.1.31 &copy;
<a href="mailto:aroha\@kats.cx">Kats Sakuma</a>, 2002-</p>
<a href="http://aroha.kats.cx/" target="_blank">
<img src="images/banner.gif" width="200" height="40" alt="あろはわーくす"></a>
</address>

</body>
</html>
__HTML01__
# --- --- --- 表示 01 ここまで

exit;


