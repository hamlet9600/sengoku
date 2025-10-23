# ---------------------------------------------------------
#
#              戦国掲示板 v1.31.0000
#
#      (C) Kats Sakuma, 2002-, All Rights Reserved.
#
#	Library name: message.pl
#	Description:
#		定型画面（メッセージ/エラー）出力のためのライブラリ
#	Dependency: NONE
#
# ---------------------------------------------------------
#	Update Date		App Version		Description
#	-- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- --
#	2002/04/16		1.00.0000		新規作成
#
# ---------------------------------------------------------


# --- --- --- サブルーチン

# --- ShowError
# --- エラー画面を出力する
#
# 引数: エラーコード,
#       戻り先URL
# 返値: なし

sub ShowError
{
	my ($erc, $retad) = @_;

#				 '000' => '',
	my %erttl = ('001' => '管理パスワード設定済',
				 '002' => '管理パスワード不一致',
				 '101' => '二重投稿',
				 '102' => '連続投稿',
				 '103' => '二重・連続投稿',
				 '104' => '無効メソッド',
				 '105' => '無効メールアドレス',
				 '106' => '無効URL',
				 '107' => '文字数オーバー',
				 '201' => 'データ破損',
				 '301' => 'ユーザ名重複',
				 '302' => '武将名重複',
				 '401' => '無効ユーザ名',
				 '402' => 'パスワード不一致',
				 '501' => 'ログオンデータなし',
				 '502' => 'ログオンデータ不正',
				 '601' => '無効ファイル名'
				 );
	my %erstr = ('001' => '<p>既に管理パスワードは設定されています。</p><p>管理パスワードの変更は管理画面から行ってください。</p>',
				 '002' => '<p>管理パスワードが一致しません。</p><p>確認のうえ正しい管理パスワードを入力してください。</p>',
				 '101' => '<p>以前と同じ内容の投稿はできません。</p><p>内容を書き直してから再度投稿してください。</p>',
				 '102' => "<p>設定により、一度投稿した後$S_postlock分間は投稿ができません。<\/p><p>$S_postlock分間待ってから再度投稿してください。<\/p>",
				 '103' => "<p>以前と同じ内容の投稿はできません。また、設定により、一度投稿した後$S_postlock分間は投稿ができません。<\/p><p>内容を書き直し、$S_postlock分間待ってから再度投稿してください。<\/p>",
				 '104' => '<p>ページ上の送信フォーム以外からの送信はできません。</p><p>送信フォームから再度送信してください。</p>',
				 '105' => '<p>入力されたメールアドレスが正しくありません。</p><p>確認のうえ再度投稿してください。</p>',
				 '106' => '<p>入力されたホームページアドレス（URL）が正しくありません。</p><p>確認のうえ再度投稿してください。</p>',
				 '107' => "<p>設定により投稿内容は$S_byteperresバイトまでに制限されています。<\/p><p>内容を書き直してから再度投稿してください。<\/p>",
				 '201' => '<p>登録した武将データが失われています。</p><p>そのままゲームを続行することができませんのでユーザ情報も削除しました。</p><p>再度参加登録をしてください。</p>',
				 '301' => '<p>入力されたお名前は既に他のユーザが使用しています。</p><p>別のお名前で再度登録し直してください。</p>',
				 '302' => '<p>入力された武将名は既に他のユーザが使用しています。</p><p>別の武将名で再度登録し直してください。</p>',
				 '401' => '<p>入力されたお名前は登録されていません。</p><p>お名前を再度確認してください。</p>',
				 '402' => '<p>入力されたパスワードが正しくありません。</p><p>パスワードを再度確認してください。</p>',
				 '501' => '<p>お名前とパスワードを入力して開いた画面からの変更しか受け付けられません。</p><p>再度お名前とパスワードを入力して変更画面を開いてください。</p>',
				 '502' => '<p>変更画面を開くときに入力したお名前とパスワードが登録済情報と一致していません。</p><p>再度お名前とパスワードを入力して変更画面を開いてください。</p>',
				 '601' => '<p>指定されたファイル名に、ファイル名として無効な文字が含まれています。</p><p>半角英数字のみのファイル名を指定してください。</p>'
				 );

	my $etitle = $erttl{$erc};
	my $estr = $erstr{$erc};

	print <<"__HTML_ERR__";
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
<title>戦国掲示板</title>
</head>
<body>

<div align="center">
<h3>$etitle</h3>
<table width="600" border="0" cellpadding="15" cellspacing="0">
	<tr>
		<td bgcolor="#FFFFFF" width="400">
			<span class="sm">エラーコード：$erc</span>
			<p>$estr</p>
			<p align="center"><a href="$retad"><img src="images/back.gif" alt="戻る" border="0"></a></p>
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

__HTML_ERR__

	exit;
}


# --- ShowMessage
# --- メッセージ画面を出力する
#
# 引数: タイトル,
#       メッセージ内容,
#       戻り先URL
# 返値: なし

sub ShowMessage
{
	my ($title, $message, $retad) = @_;

	print <<"__HTML_MSG__";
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
<title>戦国掲示板【$title】</title>
</head>
<body>

<div align="center">
<h4>$title</h4>
<table width="600" border="0" cellspacing="0" cellpadding="15" >
	<tr>
		<td width="600" bgcolor="#FFFFFF">$message
			<p align="center"><a href="$retad"><img src="images/back.gif" alt="戻る" border="0"></a></p>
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

__HTML_MSG__

	exit;
}


1;

