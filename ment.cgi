#! /usr/local/bin/perl

# ---------------------------------------------------------
#
#              戦国掲示板 v1.31.0000
#
#      (C) Kats Sakuma, 2002-, All Rights Reserved.
#
#	Program name: ment.cgi
#	Description:
#		管理画面出力のためのプログラム
#
# ---------------------------------------------------------
#	Update Date		App Version		Description
#	-- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- --
#	2002/05/06		1.00.0000		新規作成
#	2004/04/01		1.31.0000		アクセス制限機能の追加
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
require 'time.pl';
require 'cookie.pl';
require 'setting.pl';

# --- --- --- メインルーチン

# フォームデータの取得
&ReadParse(*inpt);

# メソッドチェック
if( $ENV{'REQUEST_METHOD'} ne 'POST' ){
	# POST（フォームからの入力）でない場合
	&ShowError(104, 'index.cgi');
}

# パスワードチェック
@admps = &ReadFile('dat/admpass.cgi');
if($#admps < 0){
	# 未設定
	#（未設定とわかると他人に勝手に設定される恐れが
	#  あるため、パスワード不一致エラーを出す）
	&ShowError('002', 'index.cgi');
}
if($admps[0] ne crypt($inpt{'pw'}, $admps[0])){
	# 不一致
	&ShowError('002', 'index.cgi');
}

# セッションクッキー書込
%cookie = ('EncdAdmPass' => $admps[0]);
&WriteSessionCookie(\%cookie);

# HTML表示
# 表示 01 --- --- ---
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

function Check1( frm ){

	var flg = false;

	if(frm.targ.checked){
		return true;
	}
	for(i=0; i<frm.targ.length; i++){
		flg = flg || frm.targ[i].checked;
	}
	if( ! flg ){
		alert('対象を選択してください');
	}
	return flg;
}

function Check2( frm ){

	if( frm.file.value == '' ){
		alert('ファイル名を入力してください');
		return false;
	}else{
		return true;
	}
}

function Check3( frm ){

	if( frm.newpw1.value == '' ){
		alert('新しいパスワードを入力してください');
		return false;
	}else if( frm.newpw1.value.length < 2 ){
		alert('新しいパスワードは2文字以上で指定してください');
		return false;
	}else if( frm.newpw2.value == '' ){
		alert('確認パスワードを入力してください');
		return false;
	}else if( frm.newpw1.value != frm.newpw2.value ){
		alert('確認パスワードが一致していません');
		return false;
	}else{
		return true;
	}
}

function InitData( frm ){

	var ret = confirm('本当に初期化してもよいですか？');
	if( ret ){
		location.href = 'initdata.cgi';
	}
}

function SubmDel(){

	document.all.item('submtype').value = 'delres';
	document.all.item('resment').submit();
}

function SubmLock(){

	document.all.item('submtype').value = 'lock';
	document.all.item('resment').submit();
}
//-->
</script>
<title>戦国掲示板【管理画面】</title>
</head>
<body>

<div align="center">
<p><img src="images/title.gif" alt="戦国掲示板"></p>
<h4>管理画面</h4>
<table width="600" border="0" cellspacing="0" cellpadding="15" >
	<tr>
		<td width="600" bgcolor="#FFFFFF">
			<h5>投稿削除/アクセス制限</h5>
			<p>削除：対象の投稿にチェックして「削除」ボタンを押してください。</p>
			<p><span class="sm">親投稿を削除するとその子投稿も同時に削除されます。</span></p>
			<p>アクセス制限：対象の投稿にチェックして「アクセス制限」ボタンを押してください。</p>
			<form method="POST" id="resment" action="delres.cgi" onSubmit="return Check1(this)">
			<input type="hidden" id="submtype" name="submtype" value="">
			<table width="550" border="0" cellspacing="0" cellpadding="5" class="form">
				<tr bgcolor="#FFCCCC">
					<th width="50">チェック</th>
					<th width="50">番号</th>
					<th width="150">タイトル</th>
					<th width="150">投稿者</th>
					<th width="150">投稿日時</th>
				</tr>
__HTML01__
# --- --- --- 表示 01 ここまで

# 全ログデータ取得
@logs = &QueryRecord('dat/log.cgi','2','0');
# 全ログループ
foreach $log (@logs){
	@buf = split("\t", $log);
	$tm = &FormatTime($buf[4]);
	# 表示 02 --- --- ---
	print <<"__HTML02__";
				<tr>
					<td width="50"><input type="checkbox" name="targ" value="$buf[0]_$buf[1]"></td>
					<td width="50">$buf[0] - $buf[1]</td>
					<td width="150">$buf[7]</td>
					<td width="150">$buf[3]</td>
					<td width="150">$tm</td>
				</tr>
__HTML02__
	# --- --- --- 表示 02 ここまで
}

# 表示 03 --- --- ---
print <<"__HTML03__";
			</table><br>
			<input type="button" value="削除" class="btn" onClick="JavaScript:SubmDel();">
			<input type="button" value="アクセス制限" class="btn" onClick="JavaScript:SubmLock();">
			</form>
			<h5>ログファイル作成</h5>
			<p>作成するファイルの名前を記入して「作成」ボタンを押してください。</p>
			<form method="POST" action="makelog.cgi" onSubmit="return Check2(this)">
			<p><tt>$S_locatedir<input type="text" name="file" size="18" maxlength="15">.html</tt></p>
			<input type="submit" value="作成" class="btn">
			</form>
			<h5>登録データ削除</h5>
			<p>削除対象の登録者にチェックして「削除」ボタンを押してください。</p>
			<form method="POST" action="deluser.cgi" onSubmit="return Check1(this)">
			<table width="550" border="0" cellspacing="0" cellpadding="5" class="form">
				<tr bgcolor="#FFCCCC">
					<th width="50">チェック</th>
					<th width="100">名前</th>
					<th width="150">武将名</th>
					<th width="100">身分</th>
					<th width="150">最終投稿</th>
				</tr>
__HTML03__
# --- --- --- 表示 03 ここまで

# 全ユーザデータ取得
@users = &ReadFile('dat/users.cgi');

# 全ユーザループ
foreach $user (@users){
	@buf = split("\t", $user);
	@chr = &ReadRecord('dat/chr.cgi', '0', $buf[3]);
	$tm = &FormatTime($buf[4]);
	@clsname = ('', '足軽','組頭','侍大将','部将','重臣','大名');

# 表示 04 --- --- ---
print <<"__HTML04__";
				<tr>
					<td width="50"><input type="checkbox" name="targ" value="$buf[0]"></td>
					<td width="100">$buf[1]</td>
					<td width="150">$chr[4]$chr[5]</td>
					<td width="100">$clsname[$chr[2]]</td>
					<td width="150">$tm</td>
				</tr>
__HTML04__
# --- --- --- 表示 04 ここまで
}


# 表示 05 --- --- ---
print <<'__HTML05__';
			</table><br>
			<input type="submit" value="削除" class="btn">
			</form>
			<h5>管理パスワード変更</h5>
			<p>新しいパスワード（二箇所）を記入して「変更」を押してください。</p>
			<form method="POST" action="newpass.cgi" onSubmit="return Check3(this)">
			<table width="300" border="0" cellspacing="0" cellpadding="5" class="form">
				<tr>
					<td width="150">新しいパスワード</td>
					<td width="150"><input type="password" name="newpw1" size="12" maxlength="8"></td>
				</tr>
				<tr>
					<td width="150"><span class="sm">確認のためもう一度パスワード</span></td>
					<td width="150"><input type="password" name="newpw2" size="12" maxlength="8"></td>
				</tr>
				<tr>
					<td width="150">&nbsp;</td>
					<td width="150"><input type="submit" class="btn" value="登録"></td>
				</tr>
			</table>
			</form>
			<h5>ゲームデータ初期化</h5>
			<p>「初期化」を押してください。</p>
			<input type="button" class="btn" value="初期化" onclick="InitData()">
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
__HTML05__
# 表示 05 ここまで --- --- ---

exit;

