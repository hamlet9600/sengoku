#! /usr/local/bin/perl

# ---------------------------------------------------------
#
#              戦国掲示板 v1.31.0000
#
#      (C) Kats Sakuma, 2002-, All Rights Reserved.
#
#	Program name: regadmin.cgi
#	Description:
#		管理者パスワード設定画面のためのプログラム
#
# ---------------------------------------------------------
#	Update Date		App Version		Description
#	-- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- --
#	2002/05/06		1.00.0000		新規作成
#
# ---------------------------------------------------------

# --- --- --- Perl バージョン要求
require 5.004;

# --- --- --- ライブラリパス
use lib 'lib';

# --- --- --- インクルード
require 'filerw.pl';
require 'message.pl';

# --- --- --- メインルーチン

# 既存チェック
@chk = &ReadFile('dat/admpass.cgi');
if($#chk >= 0){
	# 設定済
	&ShowError('001', 'index.cgi');
}

# HTML表示
print <<'__HTML01__';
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

function Check( frm ){

	if( frm.pw1.value == '' ){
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
	}else{
		return true;
	}

}

//-->
</script>
<title>戦国掲示板【管理パスワード登録】</title>
</head>
<body>

<div align="center">
<h4>管理パスワード登録</h4>
<table width="600" border="0" cellspacing="0" cellpadding="15">
	<tr>
		<td width="600" bgcolor="#FFFFFF">
			<p>管理者用パスワードを記入して「登録」ボタンを押してください。</p>
			<form method="POST" action="regadmin.cgi" onSubmit="return Check(this)">
			<table width="300" border="0" cellspacing="0" cellpadding="5" class="form">
				<tr>
					<td width="150">パスワード</td>
					<td width="150"><input type="password" name="pw1" size="12" maxlength="8"></td>
				</tr>
				<tr>
					<td width="150"><span class="sm">確認のためもう一度パスワード</span></td>
					<td width="150"><input type="password" name="pw2" size="12" maxlength="8"></td>
				</tr>
				<tr>
					<td width="150">&nbsp;</td>
					<td width="150"><input type="submit" class="btn" value="登録"></td>
				</tr>
			</table>
			</form>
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

exit;

