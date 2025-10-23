#! /usr/local/bin/perl

# ---------------------------------------------------------
#
#              戦国掲示板 v1.31.0000
#
#      (C) Kats Sakuma, 2002-, All Rights Reserved.
#
#	Program name: join.cgi
#	Description:
#		参加登録フォーム表示のためのプログラム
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
require 'filerw.pl';

# --- --- --- メインルーチン

# HTML表示

# 表示 01 --- --- ---
print <<'__HTML01__';
Content-type: text/html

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

	if( frm.un.value == '' ){
		alert('お名前を入力してください');
		return false;
	}else if( frm.pw1.value == '' ){
		alert('パスワードを入力してください');
		return false;
	}else if( frm.pw1.value.length < 2 ){
		alert('パスワードは2文字以上で指定してください');
		return false;
	}else if( frm.pw2.value == '' ){
		alert('確認パスワードを入力してください');
		return false;
	}else if( frm.pw1.value != frm.pw2.value ){
		alert('確認パスワードが一致していません');
		return false;
	} else if( frm.chrn1.value == '' ){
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
<title>戦国掲示板【参加登録フォーム】</title>
</head>
<body>

<div align="center">
<p><img src="images/title.gif" alt="戦国掲示板"></p>
<h4>参加登録</h4>
<table width="600" border="0" cellspacing="0" cellpadding="15" >
	<tr>
		<td width="600" bgcolor="#FFFFFF">
			<p>必要事項を記入して「登録」ボタンを押してください。</p>
			<p><span class="sm">説明のページは<a href="howto.html">こちら</a></span></p>
			<form method="POST" action="reguser.cgi" onSubmit="return Check(this)">
			<table width="550" border="0" cellspacing="0" cellpadding="5" class="form">
				<tr>
					<td width="150">お名前</td>
					<td width="400"><input type="text" name="un" size="20" maxlength="20"></td>
				</tr>
				<tr>
					<td width="150">パスワード</td>
					<td width="400"><input type="password" name="pw1" size="12" maxlength="8"></td>
				</tr>
				<tr>
					<td width="150"><span class="sm">確認のためもう一度パスワード</span></td>
					<td width="400"><input type="password" name="pw2" size="12" maxlength="8"></td>
				</tr>
				<tr>
					<td width="150">武将名</td>
					<td width="400">
						姓<input type="text" name="chrn1" size="8" maxlength="4">
						名<input type="text" name="chrn2" size="12" maxlength="6">
						<input type="button" value="自動生成" class="btn" style="margin-left:15px;" onClick="generateChrname('chrn1','chrn2');">
					</td>
				</tr>
				<tr>
					<td width="150" valign="top">武将イメージ</td>
					<td width="400">
						<nobr><input type="radio" name="chrimg" value="11"><img src="images/prt_11.gif" width="50" height="50">
						<input type="radio" name="chrimg" value="12"><img src="images/prt_12.gif" width="50" height="50">
						<input type="radio" name="chrimg" value="13"><img src="images/prt_13.gif" width="50" height="50">
						<input type="radio" name="chrimg" value="14"><img src="images/prt_14.gif" width="50" height="50">
						<input type="radio" name="chrimg" value="15"><img src="images/prt_15.gif" width="50" height="50"></nobr><br>
						<nobr><input type="radio" name="chrimg" value="16"><img src="images/prt_16.gif" width="50" height="50">
						<input type="radio" name="chrimg" value="17"><img src="images/prt_17.gif" width="50" height="50">
						<input type="radio" name="chrimg" value="18"><img src="images/prt_18.gif" width="50" height="50">
						<input type="radio" name="chrimg" value="19"><img src="images/prt_19.gif" width="50" height="50">
						<input type="radio" name="chrimg" value="20"><img src="images/prt_20.gif" width="50" height="50"></nobr>
						<br><input type="radio" name="chrimg" value="0">直接URL指定：<input type="text" name="ciurl" size="40" maxlength="240" value="http://">
					</td>
				</tr>
				<tr>
					<td width="150">所属大名</td>
					<td width="400">
						<select name="lord">
__HTML01__
# --- --- --- 表示 01 ここまで

# 全大名リストの取得
@lords = &QueryRecord('dat/chr.cgi', '2', '6');

foreach $lord (@lords){
	@ldat = split("\t", $lord);
	print "\t\t\t\t\t\t\t<option value=\"$ldat[0]\">$ldat[4]$ldat[5]\n";
}

# 表示 02 --- --- ---
print <<'__HTML02__';
						</select>
					</td>
				</tr>
				<tr>
					<td width="150">&nbsp;</td>
					<td width="400"><input type="submit" class="btn" value="登録"></td>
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
__HTML02__
# --- --- --- 表示 02 ここまで

exit;

