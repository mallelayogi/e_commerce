from flask import Flask,redirect,render_template,url_for,request,session,flash,make_response,jsonify
from otp import genotp
from werkzeug.utils import secure_filename
from flask_session import Session
from mails import mail_send
from etoken import endata, dcdata
import bcrypt
import os
import re
import razorpay
import pdfkit
from mysql.connector import (connection)
client = razorpay.Client(auth=("rzp_test_Ry6kUuCToGLHZW", "7htdaHlVlg9HXCRtcR9kTmH5"))
mydb = connection.MySQLConnection(user='root',host='localhost',password='Yogi@251579',database='e_commerce')

Base_DIR = os.path.abspath(os.path.dirname(__file__))
UPLOAD_FLODER = os.path.join(Base_DIR,'static','uploads')
ALLOWED_EXTENSIONS = {'jpg','png','jpeg','gif','webp'}
MAX_CONTENT_LENGTH = 6 * 1024 * 1024
os.makedirs(UPLOAD_FLODER,exist_ok=True)


app=Flask(__name__)
config = pdfkit.configuration(wkhtmltopdf = 'C:/Program Files/wkhtmltopdf/bin/wkhtmltopdf.exe')

app.config['SESSION_TYPE']='filesystem'
app.config['UPLOAD_FOLDER'] = UPLOAD_FLODER
app.config['MAX_CONTENT_LENGTH']=MAX_CONTENT_LENGTH
Session(app)
app.secret_key = 'ecomm@123'


@app.route('/')
def index():
    return render_template('welcome.html')


@app.route('/home')
def home():
    try:
        cursor = mydb.cursor(buffered=True)
        cursor.execute('select bin_to_uuid(itemid),item_name,item_desc, item_about, item_cost, item_quantity, item_category, filename from items')
        allitems_data = cursor.fetchall()
        cursor.close()
    except Exception as e:
        app.logger.exception(f'Could not get item details {e}')
        flash('Could not get item details')
        return redirect(url_for('home'))
    else:
        return render_template('index.html',allitems_data=allitems_data)


@app.route('/admincreate',methods=['GET','POST'])
def admincreate():
    if request.method=='POST':
        username = request.form.get('username').strip()
        useremail = request.form.get('email').strip()
        userpassword = request.form.get('password').strip()
        useraddress = request.form.get('address').strip()
        agree = request.form.get('agree').strip()
        gotp = genotp()
        userdata = {'username':username,'useremail':useremail,'userpassword':userpassword,'useraddress':useraddress,'useragree':agree,'serverotp':gotp}
        subject = f'Admin registartion for E-commerce'
        body = f'use the given OTP {gotp} for login'
        mail_send(to=useremail,subject=subject,body=body)
        flash('OTP is send to your Email')
        return redirect(url_for('otpverify',data=endata(userdata)))

    return render_template('admincreate.html')


@app.route('/otpverify<data>',methods=['GET','POST'])
def otpverify(data):
    try:
        user_details = dcdata(data)
    except Exception as e:
        app.print(e)
        flash('Could not verify OTP')
        return redirect(url_for('admincreate'))
    else:
        if request.method=='POST':
            userotp = request.form.get('otp').strip()
            if userotp == user_details['serverotp']:
                try:
                    password=user_details['userpassword'].encode('utf-8')
                    hashpassword = bcrypt.hashpw(password, bcrypt.gensalt())
                    # print(hashpassword)
                    cursor = mydb.cursor(buffered=True)
                    cursor.execute('insert into admindata(adminid,username,useremail,userpassword,useraddress,agree) values (uuid_to_bin(uuid()),%s,%s,%s,%s,%s)',[user_details['username'],user_details['useremail'],hashpassword,user_details['useraddress'],user_details['useragree']])
                    mydb.commit()
                    cursor.close()
                except Exception as e:
                    print(e)
                    flash('could not store data')
                    return redirect(url_for('admincreate'))
                else:
                    return redirect(url_for('adminlogin'))
            else:
                flash('OTP wrong')
                return redirect(url_for('otpverify',data=data))

    return render_template('adminotp.html')


@app.route('/adminlogin',methods=['GET','POST'])
def adminlogin():
    if request.method=='POST':
        login_email = request.form.get('email').strip()
        login_password = request.form.get('password').strip()
        try:
            cursor = mydb.cursor(buffered=True)
            cursor.execute('select count(*) from admindata where useremail=%s',[login_email])
            count_email = cursor.fetchone()[0]
            cursor.close()
        except Exception as e:
            app.logger.exception('not verify email')
            flash('Could not verify email')
            return redirect(url_for('adminlogin'))
        else:
            if count_email == 1:
                try:
                    cursor = mydb.cursor(buffered=True)
                    cursor.execute('select userpassword from admindata where useremail=%s',[login_email])
                    stored_password = cursor.fetchone()[0]
                except Exception as e:
                    app.logger.exception('not verify password')
                    flash('Could not verify password')
                    return redirect(url_for('adminlogin'))
                else:
                    if bcrypt.checkpw(login_password.encode('utf-8'),stored_password):
                        session['admin'] = login_email
                        return redirect(url_for('admindashboard'))
                    else:
                        flash('Password Wrong')
                        return redirect(url_for('adminlogin'))
            elif count_email == 0:
                flash('Email not found')
                return redirect(url_for('adminlogin'))

    return render_template('adminlogin.html')


@app.route('/admindashboard')
def admindashboard():
    if session.get('admin'):
        return render_template('adminpanel.html')
    else:
        flash('Please login')
        return redirect(url_for('adminlogin'))

def allowed_file(filename:str)->bool:
    return '.' in filename and filename.rsplit('.')[-1].lower() in ALLOWED_EXTENSIONS


@app.route('/additem',methods=['GET','POST'])
def additem():
    if session.get('admin'):
        if request.method=='POST':
            item_name = request.form.get('title').strip()
            item_desc = request.form.get('Description').strip()
            item_about = request.form.get('About_item').strip()
            item_quantity = request.form.get('quantity').strip()
            item_price = request.form.get('price').strip()
            item_category = request.form.get('category').strip()
            item_image = request.files.get('file')

            filename = None
            if item_image and item_image.filename:
                if not allowed_file(item_image.filename):
                    flash('File type not allowed: png,jpg,webp,gif')
                    return redirect(url_for('additem'))
                orig_secure = secure_filename(item_image.filename)
                ext = os.path.splitext(orig_secure)[1]
                filename = genotp()+ext
                save_path = os.path.join(app.config['UPLOAD_FOLDER'],filename)
                try:
                    item_image.save(save_path)
                except Exception as e:
                    app.logger.exception(f'Failed to save upload file {e}')
                    flash('Failed to save upload file')
                    return redirect(url_for('additem'))

            # Insert item in DB

            try:
                cursor = mydb.cursor(buffered=True)
                cursor.execute('select adminid from admindata where useremail=%s',[session.get('admin')])
                user = cursor.fetchone()[0]
                cursor.execute('insert into items(itemid, item_name, item_desc, item_about, item_cost, item_quantity, item_category, filename, added_by) values (uuid_to_bin(uuid()),%s,%s,%s,%s,%s,%s,%s,%s)',[item_name, item_desc, item_about, item_price, item_quantity, item_category, filename, user])
                mydb.commit()
                cursor.close()
            except Exception as e:
                app.logger.exception(f'DB insert fail{e}')
                flash('Could not store item details')
                if filename:
                    try:
                        os.remove(save_path)
                    except Exception as e:
                        flash('Could not remove saved file')
                return redirect(url_for('additem'))
            else:
                flash('Item details added Successfully')
                return redirect(url_for('additem'))

        return render_template('additem.html')
    else:
        flash('Please login to add items')
        return redirect(url_for('adminlogin'))


@app.route('/viewallitems')
def viewallitems():
    if session.get('admin'):
        try:
            cursor = mydb.cursor(buffered=True)
            cursor.execute('select adminid from admindata where useremail=%s',[session.get('admin')])
            user = cursor.fetchone()[0]
            if user:
                cursor.execute('select bin_to_uuid(itemid), item_name, item_desc, item_about, item_cost, item_quantity, item_category, filename from items where added_by=%s',[user])
                allitems_data = cursor.fetchall()
                cursor.close()
                return render_template('viewall_items.html',allitems_data=allitems_data)
            else:
                flash('Could not verify user details')
                return redirect(url_for('admindashboard'))
        except Exception as e:
            app.logger.exception(f'Could not get item details {e}')
            flash('could not get item details')
            return redirect(url_for('admindashboard'))

    else:
        flash('Please login to viwe items')
        return redirect(url_for('adminlogin'))


@app.route('/viewitem/<itemid>')
def viewitem(itemid):
    if session.get('admin'):
        try:
            cursor = mydb.cursor(buffered=True)
            cursor.execute('select adminid from admindata where useremail=%s',[session.get('admin')])
            user = cursor.fetchone()[0]
            if user:
                cursor.execute('select bin_to_uuid(itemid), item_name, item_desc, item_about, item_cost, item_quantity, item_category, filename from items where added_by=%s and itemid=uuid_to_bin(%s)',[user,itemid])
                storeditem_data = cursor.fetchone()
                cursor.close()
                return render_template('view_item.html',storeditem_data=storeditem_data)
            else:
                flash('Could not verify user details')
                return redirect(url_for('admindashboard'))
        except Exception as e:
            app.logger.exception(f'Could not get item details {e}')
            flash('could not get item details')
            return redirect(url_for('admindashboard'))

    else:
        flash('Please login to viwe items')
        return redirect(url_for('adminlogin'))


@app.route('/deleteitem/<itemid>')
def deleteitem(itemid):
    if session.get('admin'):
        try:
            cursor = mydb.cursor(buffered=True)
            cursor.execute('select adminid from admindata where useremail=%s',[session.get('admin')])
            user = cursor.fetchone()[0]
            if user:
                cursor.execute('select bin_to_uuid(itemid), item_name, item_desc, item_about, item_cost, item_quantity, item_category, filename from items where added_by=%s and itemid=uuid_to_bin(%s)',[user,itemid])
                storeditem_data = cursor.fetchone()
                cursor.close()
                try:
                    remove_path = os.path.join(app.config['UPLOAD_FOLDER'],storeditem_data[7])
                    if remove_path:
                        os.remove(remove_path)
                    else:
                        flash('file not found')
                        return redirect(url_for('viewallitems'))
                except Exception as e:
                    print(e)
                    flash('could not delete the item in static')
                    return redirect(url_for('viewallitems'))
            else:
                flash('Could not verify user details')
                return redirect(url_for('admindashboard'))
        except Exception as e:
            app.logger.exception(f'Could not get item details {e}')
            flash('could not get item details')
            return redirect(url_for('admindashboard'))
        
        try:
            cursor = mydb.cursor(buffered=True)
            cursor.execute('select adminid from admindata where useremail=%s',[session.get('admin')])
            user = cursor.fetchone()[0]
            if user:
                cursor.execute('delete from items where added_by=%s and itemid=uuid_to_bin(%s)',[user,itemid])
                mydb.commit()
                cursor.close()
                flash('Item deleted successfully')
                return redirect(url_for('viewallitems'))
            else:
                flash('could not verify user details')
                return redirect(url_for('admindashboard'))

        except Exception as e:
            app.logger.exception(f'Could not delete item details {e}')
            flash('could not delete item details')
            return redirect(url_for('admindashboard'))
    else:
        flash('Please login to delete item')
        return redirect(url_for('adminlogin'))


@app.route('/updateitem/<itemid>',methods=['GET','POST'])
def updateitem(itemid):
    if session.get('admin'):
        try:
            cursor = mydb.cursor(buffered=True)
            cursor.execute('select adminid from admindata where useremail=%s',[session.get('admin')])
            user = cursor.fetchone()[0]
            if user:
                cursor.execute('select bin_to_uuid(itemid), item_name, item_desc, item_about, item_cost, item_quantity, item_category, filename from items where added_by=%s and itemid=uuid_to_bin(%s)',[user,itemid])
                storeditem_data = cursor.fetchone()
                cursor.close()
            else:
                flash('Could not verify user details')
                return redirect(url_for('admindashboard'))
        except Exception as e:
            app.logger.exception(f'Could not get item details {e}')
            flash('could not get item details')
            return redirect(url_for('admindashboard'))
        else:
            if request.method=='POST':
                updateitem_name = request.form.get('title').strip()
                updateitem_desc = request.form.get('Description').strip()
                updateitem_about = request.form.get('About_item').strip()
                updateitem_quantity = request.form.get('quantity').strip()
                updateitem_price = request.form.get('price').strip()
                updateitem_category = request.form.get('category').strip()
                updateitem_image = request.files.get('file')

                filename = updateitem_image.filename
                if filename == '':
                    filename = storeditem_data[7]

                if updateitem_image and updateitem_image.filename:
                    if not allowed_file(updateitem_image.filename):
                        flash('File type not allowed: png,jpg,webp,gif')
                        return redirect(url_for('updateitem',itemid=itemid))
                    orig_secure = secure_filename(updateitem_image.filename)
                    ext = os.path.splitext(orig_secure)[1]
                    filename = genotp()+ext
                    save_path = os.path.join(app.config['UPLOAD_FOLDER'],filename)
                    try:
                        updateitem_image.save(save_path)
                        remove_path = os.path.join(app.config['UPLOAD_FOLDER'], storeditem_data[7])
                        os.remove(remove_path)
                    except Exception as e:
                        app.logger.exception(f'Failed to update upload file {e}')
                        flash('Failed to update upload file')
                        return redirect(url_for('updateitem',itemid=itemid))

                # Insert item in DB

                try:
                    cursor = mydb.cursor(buffered=True)
                    cursor.execute('select adminid from admindata where useremail=%s',[session.get('admin')])
                    user = cursor.fetchone()[0]
                    cursor.execute('update items set item_name=%s, item_desc=%s, item_about=%s, item_cost=%s, item_quantity=%s, item_category=%s, filename=%s where added_by=%s and itemid=uuid_to_bin(%s)', [updateitem_name, updateitem_desc, updateitem_about, updateitem_price, updateitem_quantity, updateitem_category, filename, user, itemid])
                    mydb.commit()
                    cursor.close()
                except Exception as e:
                    app.logger.exception(f'DB insert fail{e}')
                    flash('Could not update item details')
                    if filename:
                        try:
                            os.remove(save_path)
                        except Exception as e:
                            flash('Could not remove saved file')
                    return redirect(url_for('updateitem',itemid=itemid))
                else:
                    flash('Item details updated Successfully')
                    return redirect(url_for('updateitem',itemid=itemid))

            return render_template('updateitem.html',storeditem_data=storeditem_data)

    else:
        flash('Please login to viwe items')
        return redirect(url_for('adminlogin'))


@app.route('/adminupdate',methods=['GET','POST'])
def adminupdate():
    if session.get('admin'):
        try:
            cursor = mydb.cursor(buffered=True)
            cursor.execute('select adminid, username, useraddress, filename, phone from admindata where useremail=%s',[session.get('admin')])
            admin_data = cursor.fetchone()
            cursor.close()
        except Exception as e:
            app.logger.exception(f'Could not get admin details {e}')
            flash('could not get admin details')
            return redirect(url_for('admindashboard'))
        else:
            if request.method=='POST':
                update_username = request.form.get('adminname').strip()
                update_useraddress = request.form.get('address').strip()
                update_phone = request.form.get('ph_no').strip()
                updateadmin_image = request.files.get('file')

                filename = updateadmin_image.filename
                if filename == '':
                    filename = admin_data[3]

                if updateadmin_image and updateadmin_image.filename:
                    if not allowed_file(updateadmin_image.filename):
                        flash('File type not allowed: png,jpg,webp,gif')
                        return redirect(url_for('admindashboard'))
                    orig_secure = secure_filename(updateadmin_image.filename)
                    ext = os.path.splitext(orig_secure)[1]
                    filename = genotp()+ext
                    save_path = os.path.join(app.config['UPLOAD_FOLDER'],filename)
                    try:
                        updateadmin_image.save(save_path)
                        if admin_data[3]:
                            remove_path = os.path.join(app.config['UPLOAD_FOLDER'], admin_data[3])
                            os.remove(remove_path)
                    except Exception as e:
                        app.logger.exception(f'Failed to update upload file {e}')
                        flash('Failed to update upload file')
                        return redirect(url_for('admindashboard'))

                # Insert item in DB

                try:
                    cursor = mydb.cursor(buffered=True)
                    cursor.execute('select adminid from admindata where useremail=%s',[session.get('admin')])
                    user = cursor.fetchone()[0]
                    cursor.execute('update admindata set username=%s, useraddress=%s, filename=%s, phone=%s where adminid=%s', [update_username, update_useraddress, filename, update_phone, user])
                    mydb.commit()
                    cursor.close()
                except Exception as e:
                    app.logger.exception(f'DB insert fail{e}')
                    flash('Could not update item details')
                    if filename:
                        try:
                            os.remove(save_path)
                        except Exception as e:
                            flash('Could not remove saved file')
                    return redirect(url_for('admindashboard'))
                else:
                    flash('Admin details updated Successfully')
                    return redirect(url_for('adminupdate'))

            return render_template('adminupdate.html',admin_data=admin_data)

    else:
        flash('Please login to viwe items')
        return redirect(url_for('adminlogin'))


@app.route('/adminforgotpassword',methods=['GET','POST'])
def adminforgotpassword():
    if request.method == 'POST':
        useremail = request.form.get('email').strip()
        try:
            cursor = mydb.cursor(buffered=True)
            cursor.execute('select count(*) from admindata where useremail=%s',[useremail])
            count_email=cursor.fetchone()[0]
            cursor.close()
        except Exception as e:
            print(e)
            flash('Could not verify Email')
            return redirect(url_for('home'))
        else:
            if count_email == 1:
                subject = f'Forgot password reset link for E-Commerce'
                body = f'click on the given link to reset password {url_for('adminnewpassword',data=endata(useremail), _external=True)} for login.'
                mail_send(to=useremail, subject=subject, body=body)
                flash('Reset link is send to your Email')
                return redirect(url_for('adminforgotpassword'))
            elif count_email == 0:
                flash('Email not existed')
                return redirect(url_for('home'))
    return render_template('adminforgotpassword.html')


@app.route('/adminnewpassword/<data>', methods=['GET','PUT'])
def adminnewpassword(data):
    try:
        admin_details = dcdata(data)
    except Exception as e:
        print(e)
        flash('Could not verify email')
        return redirect(url_for('adminnewpassword',data=data))
    else:
        if request.method == 'PUT':
            admin_new_password = request.get_json('new_password')['new_password']
            print(admin_new_password)
            try:
                cursor = mydb.cursor(buffered=True)
                cursor.execute('select count(*) from admindata where useremail=%s',[admin_details])
                count_email = cursor.fetchone()[0]
                cursor.close()
            except Exception as e:
                print(e)
                flash('Could not verify email')
                return redirect(url_for('adminnewpassword',data=data))
            else:
                if count_email == 1:
                    try:
                        update_password = admin_new_password.encode('utf-8')
                        hashpassword = bcrypt.hashpw(update_password, bcrypt.gensalt())
                        print(hashpassword)
                        cursor = mydb.cursor(buffered=True)
                        cursor.execute('update admindata set userpassword=%s where useremail=%s', [hashpassword, admin_details])
                        mydb.commit()
                        cursor.close()
                    except Exception as e:
                        print(e)
                        flash('Could not update data')
                        return redirect(url_for('adminnewpassword',data=data))
                    else:
                        return jsonify({"message" : "Password reset Successfully"}), 200
                elif count_email == 0:
                    flash('Email not found please check')
                    return redirect(url_for('adminnewpassword',data=data))
        return render_template('adminnewpassword.html',data=data)


@app.route('/adminlogout')
def adminlogout():
    if session.get('admin'):
        session.pop('admin')
        return redirect(url_for('adminlogin'))
    else:
        flash('Please login')
        return redirect(url_for('adminlogin'))


@app.route('/usercreate',methods=['GET','POST'])
def usercreate():
    if request.method=='POST':
        username = request.form.get('name').strip()
        useremail = request.form.get('email').strip()
        useraddress = request.form.get('address').strip()
        userphone = request.form.get('phone_no').strip()
        userpassword = request.form.get('password').strip()
        usergender = request.form.get('usergender').strip()
        try:
            cursor = mydb.cursor(buffered=True)
            cursor.execute('select count(*) from userdata where useremail=%s',[useremail])
            count_email = cursor.fetchone()[0]
            cursor.close()
        except Exception as e:
            print(e)
            flash('Could not verify email')
            return redirect(url_for('home'))
        else:
            if count_email == 0:
                gotp = genotp()
                userdata = {'username':username,'useremail':useremail,'useraddress':useraddress,'userphone':userphone,'userpassword':userpassword,'usergender':usergender,'serverotp':gotp}
                subject = f'User registartion for E-commerce'
                body = f'use the given OTP {gotp} for login'
                mail_send(to=useremail,subject=subject,body=body)
                flash('OTP is send to your Email')
                return redirect(url_for('userotpverify',data=endata(userdata)))
            elif count_email == 1:
                flash('useremail is already exists')
                return redirect(url_for('home'))

    return render_template('usersignup.html')


@app.route('/userotpverify<data>',methods=['GET','POST'])
def userotpverify(data):
    try:
        user_details = dcdata(data)
    except Exception as e:
        app.print(e)
        flash('Could not verify OTP')
        return redirect(url_for('usercreate'))
    else:
        if request.method=='POST':
            userotp = request.form.get('otp').strip()
            if userotp == user_details['serverotp']:
                try:
                    password=user_details['userpassword'].encode('utf-8')
                    hashpassword = bcrypt.hashpw(password, bcrypt.gensalt())
                    # print(hashpassword)
                    cursor = mydb.cursor(buffered=True)
                    cursor.execute('insert into userdata(userid, username, useremail, password, gender, phone, address) values (uuid_to_bin(uuid()),%s,%s,%s,%s,%s,%s)',[user_details['username'],user_details['useremail'],hashpassword,user_details['usergender'],user_details['userphone'],user_details['useraddress']])
                    mydb.commit()
                    cursor.close()
                except Exception as e:
                    print(e)
                    flash('could not store data')
                    return redirect(url_for('usercreate'))
                else:
                    return redirect(url_for('userlogin'))
                    
            else:
                flash('OTP wrong')
                return redirect(url_for('userotpverify',data=data))

    return render_template('userotp.html')


@app.route('/userlogin',methods=['GET','POST'])
def userlogin():
    if request.method=='POST':
        login_email = request.form.get('email').strip()
        login_password = request.form.get('password').strip()
        try:
            cursor = mydb.cursor(buffered=True)
            cursor.execute('select count(*) from userdata where useremail=%s',[login_email])
            count_email = cursor.fetchone()[0]
            cursor.close()
        except Exception as e:
            app.logger.exception(f'not verify email {e}')
            flash('Could not verify emailid')
            return redirect(url_for('userlogin'))
        else:
            if count_email == 1:
                try:
                    cursor = mydb.cursor(buffered=True)
                    cursor.execute('select password from userdata where useremail=%s',[login_email])
                    stored_password = cursor.fetchone()[0]
                except Exception as e:
                    app.logger.exception('not verify password')
                    flash('Could not verify password')
                    return redirect(url_for('userlogin'))
                else:
                    if bcrypt.checkpw(login_password.encode('utf-8'),stored_password):
                        session['user'] = login_email
                        if not session.get(login_email):
                            session[login_email] = {}
                        return redirect(url_for('home'))
                    else:
                        flash('Password Wrong')
                        return redirect(url_for('userlogin'))
            elif count_email == 0:
                flash('Email not found')
                return redirect(url_for('userlogin'))

    return render_template('userlogin.html')


@app.route('/addcart/<itemid>')
def addcart(itemid):
    if session.get('user'):
        try:
            cursor = mydb.cursor(buffered=True)
            cursor.execute('select bin_to_uuid(itemid), item_name, item_desc, item_about, item_cost, item_quantity, item_category, filename from items where itemid = uuid_to_bin(%s)',[itemid])
            storeditem_data = cursor.fetchone()
            cursor.close()
        except Exception as e:
            app.logger.exception(f'Could not get item details {e}')
            flash('Could not get items details')
            return redirect(url_for('home'))
        else:
            print(session)
            if itemid not in session[session.get('user')]:
                session[session.get('user')][itemid] = [storeditem_data[1], 1, storeditem_data[4], storeditem_data[6], storeditem_data[7]]
                session.modified = True
                print(session)
                flash('Item added to cart')
                return redirect(url_for('home'))
            else:
                session[session.get('user')][itemid][1]+=1
                session.modified = True
                print(session)
                flash('Item already in cart')
                return redirect(url_for('home'))
    else:
        flash('Please login to add items to cart')
        return redirect(url_for('userlogin'))


@app.route('/viewcart')
def viewcart():
    if session.get('user'):
        cart = session.get(session.get('user'))
        if 'single_buy' in session[session.get('user')]:
            session[session.get('user')].pop('single_buy')
            session.modified = True
        if not cart:
            flash('No Items in cart')
            return redirect(url_for('home'))
        subtotal = 0
        for i, j in cart.items():
            item_name = j[0]
            item_price = j[2]
            item_quantity = j[1]
            item_category = j[3]
            item_image = j[4]

            subtotal += int(item_price)*int(item_quantity)
        delivery = 40
        tax = round(subtotal * 0.05 ,2)
        grand_total = subtotal + delivery + tax

        return render_template('cart.html', items=cart, tax=tax, delivery=delivery, grand_total=grand_total, items_total=subtotal)

    else:
        flash('Please login to view cart items')
        return redirect(url_for('userlogin'))


@app.route('/updatecart/<itemid>',methods=['POST'])
def updatecart(itemid):
    if session.get('user'):
        updated_quantity = int(request.form.get('quantity'))
        cart = session.get(session.get('user'))
        if itemid in cart:
            session.get(session.get('user'))[itemid][1] = updated_quantity
            flash(f'Item Updated successfully')
            return redirect(url_for('viewcart'))
        else:
            flash('Item not found')
            return redirect(url_for('home'))
    else:
        flash('Please login')
        return redirect(url_for('userlogin'))


@app.route('/removecart/<itemid>')
def removecart(itemid):
    if session.get('user'):
        cart = session.get(session.get('user'))
        if itemid in cart:
            session.get(session.get('user')).pop(itemid)
            flash(f'Item removed successfully from cart')
            return redirect(url_for('viewcart'))
        else:
            flash('Item not found')
            return redirect(url_for('home'))
    else:
        flash('Please login')
        return redirect(url_for('userlogin'))


@app.route('/description/<itemid>')
def description(itemid):
    try:
        cursor=mydb.cursor(buffered=True)
        cursor.execute('select bin_to_uuid(itemid),item_name,item_about,item_desc,item_cost,item_quantity,item_category,filename from items where itemid=uuid_to_bin(%s)',[itemid])
        storeditem_data=cursor.fetchone()
        cursor.close()
    except Exception as e:
        app.logger.exception(f'could not get item details')
        flash('could not get item details')
        return redirect(url_for('home'))
    else:
        return render_template('desc.html',storeditem_data=storeditem_data)


@app.route('/category/<ctype>')
def category(ctype):
    try:
        cursor=mydb.cursor(buffered=True)
        cursor.execute('select bin_to_uuid(itemid),item_name,item_about,item_desc,item_cost,item_quantity,item_category,filename from items where item_category=%s',[ctype])
        storeditem_data=cursor.fetchall()
        cursor.close()
    except Exception as e:
        app.logger.exception(f'could not get item details')
        flash('could not get item details')
        return redirect(url_for('home'))
    else:
        return render_template('dashboard.html',storeditem_data=storeditem_data)


@app.route('/userlogout')
def userlogout():
    if session.get('user'):
        session.pop('user')
        return redirect(url_for('home'))
    else:
        flash('Please login')
        return redirect(url_for('userlogin'))


@app.route('/payment',methods=['GET','POST'])
def payment():
    if not session.get('user'):
        flash('Please login')
        return redirect(url_for('userlogin'))
    try:
        cart = session.get(session.get('user'))
        if 'single_buy' in session[session.get('user')]:
            cart = session[session.get('user')]['single_buy']
        if not cart:
            flash('No Items in cart')
            return redirect(url_for('home'))
        subtotal = 0
        cart_items = []
        for i, j in cart.items():
            item_name = j[0]
            item_price = j[2]
            item_quantity = j[1]
            item_category = j[3]
            item_image = j[4]

            subtotal += int(item_price)*int(item_quantity)
            cart_items.append({
                'id':i,
                'name':item_name,
                'price':item_price,
                'qty':item_quantity,
                'image':item_image,
                'category':item_category,
                'subtotal':subtotal
            })
        delivery = 40
        tax = round(subtotal * 0.05 ,2)
        grand_total = subtotal + delivery + tax
        razorpay_amount = int(grand_total * 100)

        order = client.order.create({
            "amount": razorpay_amount,
            "currency": "INR",
            "receipt": f'{session.get('user')}',
            "payment_capture":"1"
            })
        return render_template('pay.html',grand_total=grand_total, order=order, subtotal=subtotal, tax=tax, delivery=delivery, cart_items=cart_items)
    except Exception as e:
        print(e)
        flash('Could not create order')
        return redirect(url_for('home'))

    
@app.route('/success_cart',methods=['POST'])
def success_cart():
    try:
        payment_id = request.form['razorpay_payment_id']
        order_id = request.form['razorpay_order_id']
        signature = request.form['razorpay_signature']
        amount = request.form['grand_total']
        #Verify payment signature
        param_dict = {
            'razorpay_payment_id':payment_id,
            'razorpay_order_id':order_id,
            'razorpay_signature':signature
        }

        try:
            client.utility.verify_payment_signature(param_dict)
        except Exception as e:
            print(e)
            flash('Could not verify the razorpay payment details')
            return redirect(url_for('home'))
        else:
            cart = session.get(session.get('user')) 
            if 'single_buy' in session[session.get('user')]:
                cart = session[session.get('user')]['single_buy']
            if not cart:
                flash('No Items in cart')
                return redirect(url_for('home'))
            subtotal = 0
            cart_items = []
            for i, j in cart.items():
                item_name = j[0]
                item_price = j[2]
                item_quantity = j[1]
                item_category = j[3]
                item_image = j[4]

                subtotal += int(item_price)*int(item_quantity)
                cart_items.append({
                    'id':i,
                    'name':item_name,
                    'price':item_price,
                    'qty':item_quantity,
                    'image':item_image,
                    'category':item_category,
                    'subtotal':subtotal
                })
            delivery = 40
            tax = round(subtotal * 0.05 ,2)
            grand_total = subtotal + delivery + tax

            # save orders details in table
            try:
                cursor = mydb.cursor(buffered=True)
                cursor.execute('select userid from userdata where useremail=%s',[session.get('user')])
                user = cursor.fetchone()[0]
                cursor.execute('insert into orders (razorpay_orderid, razorpay_paymentid, userid, total_amount, delivery, tax, grand_total) values (%s, %s, %s, %s, %s, %s, %s)', [order_id, payment_id, user, subtotal, delivery, tax, grand_total])
                order_table_id = cursor.lastrowid
                insert_items_details = 'insert into order_items (order_id, item_id, item_name, item_price, quantity, subtotal, item_category, image_name) values (%s, uuid_to_bin(%s), %s, %s, %s, %s, %s, %s)'
                for itemid, data in cart.items():
                    item_name = data[0]
                    item_quantity = data[1]
                    item_price = data[2]
                    item_category = data[3]
                    item_image = data[4]
                    subtotal = int(item_price)*int(item_quantity)
                    cursor.execute(insert_items_details, [order_table_id, itemid, item_name, item_price, item_quantity, subtotal, item_category, item_image])
                mydb.commit()
                cursor.close()
            except Exception as e:
                print(e)
                flash('Could not store order details')
                return redirect(url_for('home'))
            else:
                # Clear the session data after [payment]
                session[session.get('user')] = {}
                if 'single_buy' in session[session.get('user')]:
                    session[session.get('user')].pop('single_buy')
                flash('Order placed successfully')
                return redirect(url_for('home'))
    except Exception as e:
        flash('could not place order')
        return redirect(url_for('home'))
    
@app.route('/myorders')
def myorders():
    if session.get('user'):
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select userid from userdata where useremail=%s',[session.get('user')])
            user = cursor.fetchone()[0]
            cursor.execute('select id, razorpay_orderid, razorpay_paymentid, userid, total_amount, delivery, tax, grand_total, status, created_at from orders where userid=%s',[user])
            myorderlist = cursor.fetchall()
            cursor.close()
        except Exception as e:
            print(e)
            flash('Could not get order list')
            return redirect(url_for('home'))
        else:
            return render_template('myorders.html', order_data=myorderlist)
    else:
        flash('Please login')
        return redirect(url_for('userlogin'))


@app.route('/order_details/<orderid>')
def order_details(orderid):
    if session.get('user'):
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select id, razorpay_orderid, razorpay_paymentid, userid, total_amount, delivery, tax, grand_total, status, created_at from orders where id=%s',[orderid])
            order_data = cursor.fetchone()
            cursor.execute('select order_id, item_id, item_name, item_price, quantity, subtotal, item_category, image_name from order_items where order_id=%s',[orderid])
            order_details = cursor.fetchall()
            cursor.close()
        except Exception as e:
            print(e)
            flash('Could not fetch order list')
            return redirect(url_for('home'))
        else:
            return render_template('order_details.html',orders_itemsdata=order_details, order_data=order_data)
    else:
        flash('Please login')
        return redirect(url_for('userlogin'))


@app.route('/invoice/<orderid>')
def invoice(orderid):
    if session.get('user'):
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select id, razorpay_orderid, razorpay_paymentid, userid, total_amount, delivery, tax, grand_total, status, created_at from orders where id=%s',[orderid])
            order_data=cursor.fetchone()
            cursor.execute('select order_id, item_id, item_name, item_price, quantity, subtotal, item_category,image_name from order_items where order_id=%s',[orderid])
            items_data=cursor.fetchall()
            cursor.close()
        except Exception as e:
            print(e)
            flash('could not get order details')
            return redirect(url_for('home'))
        else:
            html=render_template('invoice.html',order_data=order_data, orders_itemsdata=items_data)
            pdf=pdfkit.from_string(html, False, configuration=config)
            response=make_response(pdf)
            response.headers['Content-Type']='application/pdf'
            response.headers['Content-Disposition']='inline; filename=invoice_'+str(orderid)+'.pdf'
            return response
    else:
        flash('pls login first to view orders')
        return redirect(url_for('userlogin'))


@app.route('/search',methods=['POST'])
def search():
    if session.get('user'):
        search_data=request.form.get('q').strip()
        strg=['A-z0-9a-z']
        pattern=re.compile(f'^{strg}',re.IGNORECASE)
        if pattern.match(search_data):
            try:
                cursor=mydb.cursor(buffered=True)
                cursor.execute('select bin_to_uuid(itemid),item_name,item_about,item_desc,item_cost,item_quantity,item_category,filename from items where item_name like %s or item_category like %s or item_desc like %s or item_about like %s or item_cost like %s',['%'+search_data+'%','%'+search_data+'%','%'+search_data+'%','%'+search_data+'%','%'+search_data+'%'])
                search_result=cursor.fetchall()
                print(search_result)
                cursor.close()
            except Exception as e:
                print(e)
                flash('could not get search data')
                return  redirect(url_for('home'))
            else:
                return render_template('dashboard.html',storeditem_data=search_result)
        else:
            flash('invalid search input')
            return redirect(url_for('dashboard')) 
    else:
        flash('pls login first to search items')
        return redirect(url_for('userlogin'))

@app.route('/addreview/<itemid>', methods=['GET', 'POST'])
def addreview(itemid):
    if session.get('user'):
        if request.method == 'POST':
            rating = request.form['rating']
            review_text = request.form['review_text']
            try:
                cursor = mydb.cursor(buffered=True)
                cursor.execute('select userid from userdata where useremail=%s',[session.get('user')])
                user = cursor.fetchone()[0]
                cursor.execute('insert into addreview(rating, reviewtext, userid, itemid) values (%s, %s, %s, uuid_to_bin(%s))',[rating, review_text, user, itemid])
                mydb.commit()
                cursor.close()
            except Exception as e:
                flash('Could not add review')
                return redirect(url_for('description', itemid=itemid))
            else:
                flash('Review added successfully')
                return redirect(url_for('description', itemid=itemid))
        return render_template('addreview.html')

    else:
        flash('Please login to read reviews')
        return redirect(url_for('userlogin'))


@app.route('/readreview/<itemid>')
def readreview(itemid):
    try:
        cursor = mydb.cursor(buffered=True)
        cursor.execute('select * from addreview where itemid=uuid_to_bin(%s)',[itemid])
        review_data = cursor.fetchall()
        cursor.execute('select bin_to_uuid(itemid), item_name, item_desc, item_cost, item_quantity, item_category from items where itemid=uuid_to_bin(%s)', [itemid])
        item_data = cursor.fetchone()
        cursor.close()
    except Exception as e:
        flash('Could not fetch reviews')
        return redirect(url_for('description', itemid=itemid))
    else:
        return render_template('read_review.html', review_data=review_data, item_data=item_data)


@app.route('/buy_now',methods=['POST'])
def buy_now():
    if session.get('user'):
        itemid=request.form['itemid']
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select bin_to_uuid(itemid), item_name, item_desc, item_about, item_cost, item_quantity, item_category, filename from items where itemid=uuid_to_bin(%s)',[itemid])
            storeditem_data=cursor.fetchone()
            cursor.close()
        except Exception as e:
            app.logger.exception(f'could not get item details {e}')
            flash('could not get item details')
            return redirect(url_for('home'))
        else:
            session[session.get('user')]['single_buy']={itemid:[storeditem_data[1],1,storeditem_data[4],storeditem_data[6],storeditem_data[7]]}
            session.modified=True
            return redirect(url_for('payment'))
    else:
        flash('Please login first')
        return redirect(url_for('userlogin'))

@app.route('/userforgotpassword',methods=['GET','POST'])
def userforgotpassword():
    if request.method == 'POST':
        useremail = request.form.get('email').strip()
        try:
            cursor = mydb.cursor(buffered=True)
            cursor.execute('select count(*) from userdata where useremail=%s',[useremail])
            count_email=cursor.fetchone()[0]
            cursor.close()
        except Exception as e:
            print(e)
            flash('Could not verify Email')
            return redirect(url_for('home'))
        else:
            if count_email == 1:
                subject = f'Forgot password reset link for E-Commerce'
                body = f'click on the given link to reset password {url_for('usernewpassword',data=endata(useremail), _external=True)} for login.'
                mail_send(to=useremail, subject=subject, body=body)
                flash('Reset link is send to your Email')
                return redirect(url_for('userforgotpassword'))
            elif count_email == 0:
                flash('Email not existed')
                return redirect(url_for('home'))
    return render_template('userforgotpassword.html')


@app.route('/usernewpassword/<data>', methods=['GET','PUT'])
def usernewpassword(data):
    try:
        user_details = dcdata(data)
    except Exception as e:
        print(e)
        flash('Could not verify email')
        return redirect(url_for('usernewpassword',data=data))
    else:
        if request.method == 'PUT':
            user_new_password = request.get_json('new_password')['new_password']
            print(user_new_password)
            try:
                cursor = mydb.cursor(buffered=True)
                cursor.execute('select count(*) from userdata where useremail=%s',[user_details])
                count_email = cursor.fetchone()[0]
                cursor.close()
            except Exception as e:
                print(e)
                flash('Could not verify email')
                return redirect(url_for('usernewpassword',data=data))
            else:
                if count_email == 1:
                    try:
                        update_password = user_new_password.encode('utf-8')
                        hashpassword = bcrypt.hashpw(update_password, bcrypt.gensalt())
                        print(hashpassword)
                        cursor = mydb.cursor(buffered=True)
                        cursor.execute('update userdata set password=%s where useremail=%s', [hashpassword, user_details])
                        mydb.commit()
                        cursor.close()
                    except Exception as e:
                        print(e)
                        flash('Could not update data')
                        return redirect(url_for('usernewpassword',data=data))
                    else:
                        return jsonify({"message" : "Password reset Successfully"}), 200
                elif count_email == 0:
                    flash('user email not found please check')
                    return redirect(url_for('usernewpassword',data=data))
        return render_template('usernewpassword.html',data=data)


if __name__=='__main__':
    app.run(debug=True, use_reloader=True)