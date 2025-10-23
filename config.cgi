#! /usr/local/bin/perl

# ---------------------------------------------------------
#
#              戦国掲示板 v1.31.0000
#
#      (C) Kats Sakuma, 2002-, All Rights Reserved.
#
#	Program name: config.cgi
#	Description:
#		登録情報変更画面出力のためのプログラム
#
# ---------------------------------------------------------
#	Update Date		App Version		Description
#	-- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- --
#	2002/05/05		1.00.0000		新規作成
#	2003/02/25		1.30.0000		武将名自動生成機能を追加
#
# ---------------------------------------------------------

# --- --- --- Perl バージョン要求
require 5.004;

# --- --- --- ライブラリパス
use lib 'lib';

# --- --- --- インクルード
require 'cgi-lib.pl';
require 'filerw.pl';
require 'message.pl';
require 'userreg.pl';
require 'cookie.pl';
require 'gameprg.pl';

# --- --- --- メインルーチン

# フォームデータの取得
&ReadParse(*inpt);

# メソッドチェック
if( $ENV{'REQUEST_METHOD'} ne 'POST' ){
	# POST（フォームからの入力）でない場合
	&ShowError(104, 'index.cgi');
}

# パスワードチェック
$pschk = &CheckPass($inpt{'un'}, $inpt{'pw'});
if($pschk > 0){
	&ShowError(400 + $pschk, 'index.cgi');
}

# ユーザデータの取得
@usrdat = &ReadRecord('dat/users.cgi', '1', $inpt{'un'});
# 武将データの取得
@chrdat = &ReadRecord('dat/chr.cgi', '0', $usrdat[3]);

# セッションクッキーの書き込み
%cookie = ('UserName' => $inpt{'un'}, 'EncdPass' => $usrdat[2]);
&WriteSessionCookie(\%cookie);

# HTML表示
# 表示 01 --- --- ---
print <<"__HTML01__";
Content-Type: text/html

<!DOCTYPE HTML PUBLIC "-//W3C//DTD HTML 4.01 Transitional//EN">
<html>
<head>
<META http-equiv="Content-Type" content="text/html; charset=Shift_JIS">
<META http-equiv="Content-Script-Type" content="JavaScript1.1">
<META http-equiv="Content-Style-Type" content="text/css">
<script language="JavaScript" src="./lib/genename.js"></script>
<script language="JavaScript">
<!--
if(navigator.appName == 'Netscape' ){
	document.write('<link rel="STYLESHEET" href="sengoku_ns.css">');
}else{
	document.write('<link rel="STYLESHEET" href="sengoku.css">');
}

function Check( frm ){

	if( frm.chrn1.value == '' ){
		alert('武将名（姓）を入力してください');
		return false;
	} else if( frm.chrn2.value == '' ){
		alert('武将名（名）を入力してください');
		return false;
	}else{
		var ch = false;
		for(i=0; i< frm.chrimg.length; i++){
			ch |= frm.chrimg[i].checked;
		}
		if( ! ch ){
			alert('武将イメージを選択してください');
			return false;
		}else if(( frm.chrimg[frm.chrimg.length - 1].checked )
		&& (( frm.ciurl.value == '' ) || ( frm.ciurl.value == 'http://' ))){
			alert('武将イメージのURLを入力してください');
			return false;
		}else{
			return true;
		}
	}

}
//-->
</script>
<title>戦国掲示板【登録内容変更】</title>
</head>
<body>

<div align="center">
<p><img src="images/title.gif" alt="戦国掲示板"></p>
<h4>登録内容変更</h4>
<table width="600" border="0" cellspacing="0" cellpadding="15" >
	<tr>
		<td width="600" bgcolor="#FFFFFF">
			<p>変更の必要な箇所を変更して「変更」ボタンを押してください。</p>
			<p><span class="sm">説明のページは<a href="howto.html">こちら</a></span></p>
			<form method="POST" action="change.cgi" onSubmit="return Check(this)">
			<table width="550" border="0" cellspacing="0" cellpadding="5" class="form">
				<tr>
					<td width="150">お名前</td>
					<td width="400">$usrdat[1]</td>
				</tr>
				<tr>
					<td width="150">武将名</td>
					<td width="400">
						姓<input type="text" name="chrn1" size="8" maxlength="4" value="$chrdat[4]">
						名<input type="text" name="chrn2" size="12" maxlength="6" value="$chrdat[5]">
						<input type="button" value="自動生成" class="btn" style="margin-left:15px;" onClick="generateChrname('chrn1','chrn2');">
					</td>
				</tr>
				<tr>
					<td width="150" valign="top">武将イメージ</td>
					<td width="400">
__HTML01__
# --- --- --- 表示 01 ここまで

# 武将イメージリスト
@imgsel = ('') x 10;
if($chrdat[6] =~ m#^http\://# ){
	# 直接URL指定の場合
	$selzero = ' checked';
	$imgurl = $chrdat[6];
	$imgurl =~ s/^http\:\/\///;
}else{
	# 選択の場合
	$selzero = '';
	$imgurl = '';
	$imgsel[$chrdat[6] - 11] = ' checked';
}

# 表示 02 --- --- ---
print <<"__HTML02__";
						<nobr><input type="radio" name="chrimg" value="11"$imgsel[0]><img src="images/prt_11.gif" width="50" height="50">
						<input type="radio" name="chrimg" value="12"$imgsel[1]><img src="images/prt_12.gif" width="50" height="50">
						<input type="radio" name="chrimg" value="13"$imgsel[2]><img src="images/prt_13.gif" width="50" height="50">
						<input type="radio" name="chrimg" value="14"$imgsel[3]><img src="images/prt_14.gif" width="50" height="50">
						<input type="radio" name="chrimg" value="15"$imgsel[4]><img src="images/prt_15.gif" width="50" height="50"></nobr><br>
						<nobr><input type="radio" name="chrimg" value="16"$imgsel[5]><img src="images/prt_16.gif" width="50" height="50">
						<input type="radio" name="chrimg" value="17"$imgsel[6]><img src="images/prt_17.gif" width="50" height="50">
						<input type="radio" name="chrimg" value="18"$imgsel[7]><img src="images/prt_18.gif" width="50" height="50">
						<input type="radio" name="chrimg" value="19"$imgsel[8]><img src="images/prt_19.gif" width="50" height="50">
						<input type="radio" name="chrimg" value="20"$imgsel[9]><img src="images/prt_20.gif" width="50" height="50"></nobr>
						<br><input type="radio" name="chrimg" value="0"$selzero>直接URL指定：<input type="text" name="ciurl" size="40" maxlength="240" value="http://$imgurl">
					</td>
				</tr>
				<tr>
					<td width="150">所属大名</td>
					<td width="400">
__HTML02__
# --- --- --- 表示 02 ここまで

# 大名の場合は無効
if($chrdat[2] == 6){
	print "\t\t\t\t\t\t<select name=\"lord\" disabled>";
	print "\t\t\t\t\t\t\t<option value=\"$chrdat[0]\" selected>$chrdat[4]$chrdat[5]\n";
}else{
	# 大名一覧
	@lords = &QueryRecord('dat/chr.cgi', '2', '6');

	print "\t\t\t\t\t\t<select name=\"lord\">";
	foreach $lord (@lords){
		@ldat = split("\t", $lord);
		if($ldat[0] == $chrdat[7]){
			$lrdsel = ' selected';
		}else{
			$lrdsel = '';
		}
		print "\t\t\t\t\t\t\t<option value=\"$ldat[0]\"$lrdsel>$ldat[4]$ldat[5]\n";
	}
}

# 重点兵科、重点政策、攻撃対象
@atypsel = ('') x 4;
@polcsel = ('') x 4;
if($chrdat[2] > 3){
	# 部将以上の場合
	$atyp_abl = '';
	$atypsel[$chrdat[8]] = ' selected';
	$atyp_blnk = '';
}else{
	$atyp_abl = ' disabled';
	$atyp_blnk = '<option value="0" selected>---';
}
if($chrdat[2] == 6){
	# 大名の場合
	$polc_abl = '';
	$polcsel[$chrdat[9]] = ' selected';
	@targsel = ('') x ($#ngbs + 1);
	$idx = 0;
	foreach $ngbr (@ngbs){
		if($ngbr == $chrdat[10]){
			$targsel[$idx + 1] = ' selected';
		}
		$idx++;
	}
	$polc_blnk = '';
	$targ_blnk = '';
}else{
	$polc_abl = ' disabled';
	$polc_blnk = '<option value="0" selected>---';
	$targ_blnk = '<option value="0" selected>---';
}

# 表示 03 --- --- ---
print <<"__HTML03__";
						</select>
					</td>
				</tr>
				<tr>
					<td width="150">重点兵科</td>
					<td width="400">
						<select name="armtype"$atyp_abl>
							$atyp_blnk
							<option value="1"$atypsel[1]>歩兵
							<option value="2"$atypsel[2]>騎馬
							<option value="3"$atypsel[3]>鉄砲
						</select>
					</td>
				</tr>
				<tr>
					<td width="150">重点政策</td>
					<td width="400">
						<select name="policy"$polc_abl>
							$polc_blnk
							<option value="1"$polcsel[1]>領国開発
							<option value="2"$polcsel[2]>軍備増強
							<option value="3"$polcsel[3]>他家攻撃
						</select>
						攻撃対象：<select name="target"$polc_abl>
							$targ_blnk
__HTML03__
# --- --- --- 表示 03 ここまで

# 攻撃対象大名リスト
if($chrdat[2] == 6){
	@ngbs = &GetNeighbor($chrdat[0]);
	foreach $ngbr (@ngbs){
		if($ngbr == $chrdat[10]){
			$trgsel = ' selected';
		}else{
			$trgsel = '';
		}
		@targ = &ReadRecord('dat/chr.cgi', '0', $ngbr);
		print "\t\t\t\t\t\t\t<option value=\"$ngbr\"$trgsel>$targ[4]$targ[5]\n";
	}
}

# 表示 04 --- --- ---
print <<"__HTML04__";
						</select>
					</td>
				</tr>
				<tr>
					<td width="150">&nbsp;</td>
					<td width="400"><input type="submit" class="btn" value="変更"></td>
				</tr>
			</table>
			</form>
			<p align="center"><a href="index.cgi"><img src="images/back.gif" alt="戻る" border="0"></a></p>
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
__HTML04__
# --- --- --- 表示 04 ここまで
